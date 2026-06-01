import argparse
import os
import random
from datetime import datetime, timezone

import firebase_admin
from google.api_core.exceptions import PermissionDenied
from firebase_admin import credentials, firestore


SERVICE_ACCOUNT_FILE = "serviceAccountKey.json"
DEFAULT_PATIENT_ID = "patient_001"
DEFAULT_COUNT = 30


def initialize_firestore():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    key_path = os.path.join(base_dir, SERVICE_ACCOUNT_FILE)

    if not os.path.exists(key_path):
        raise FileNotFoundError(f"{SERVICE_ACCOUNT_FILE} file was not found in {base_dir}")

    if not firebase_admin._apps:
        cred = credentials.Certificate(key_path)
        firebase_admin.initialize_app(cred)

    return firestore.client()


def generate_dummy_points(count):
    points = []
    base_temp = 24.0
    base_humid = 48.0
    target_temp = 25.0
    target_humid = 50.0

    for index in range(count):
        current_temp = base_temp + random.uniform(-1.8, 1.8) + (index * 0.03)
        current_humid = base_humid + random.uniform(-7.0, 7.0) + (index * 0.08)
        points.append(
            {
                "currentTemp": round(current_temp, 1),
                "currentHumid": round(current_humid, 1),
                "targetTemp": target_temp,
                "targetHumid": target_humid,
                "deviceId": "dummy_arduino_uno_01",
                "updatedAt": datetime.now(timezone.utc),
                "sampleIndex": index + 1,
            }
        )
    return points


def create_dummy_data(patient_id, count):
    db = initialize_firestore()
    patient_ref = db.collection("patients").document(patient_id)
    patient_ref.set(
        {
            "patientId": patient_id,
            "createdAt": datetime.now(timezone.utc),
            "source": "dummy_data_script",
        },
        merge=True,
    )

    points = generate_dummy_points(count)
    latest_data = points[-1]

    doc_ref = (
        patient_ref
        .collection("environment")
        .document("main")
    )
    doc_ref.set(latest_data)

    history_ref = patient_ref.collection("environment_history")
    batch = db.batch()
    for point in points:
        history_doc = history_ref.document(f"sample_{point['sampleIndex']:03d}")
        batch.set(history_doc, point)
    batch.commit()

    return latest_data, points


def main():
    parser = argparse.ArgumentParser(description="Create dummy Firestore environment data.")
    parser.add_argument(
        "--patient-id",
        default=DEFAULT_PATIENT_ID,
        help=f"Patient document ID. Default: {DEFAULT_PATIENT_ID}",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=DEFAULT_COUNT,
        help=f"Number of random history records to create. Default: {DEFAULT_COUNT}",
    )
    args = parser.parse_args()

    try:
        latest_data, points = create_dummy_data(args.patient_id, max(1, args.count))
    except FileNotFoundError as exc:
        print(f"[ERROR] {exc}")
        print("serviceAccountKey.json 파일을 pyqt_monitor 폴더에 넣어 주세요.")
        return
    except PermissionDenied:
        print("[ERROR] Firestore 쓰기 권한이 없습니다.")
        print("Firebase Console 또는 Google Cloud Console에서 serviceAccountKey.json의 서비스 계정에 Firestore 권한을 부여하세요.")
        print("권장 역할: Cloud Datastore User 또는 Cloud Datastore Owner")
        print("또한 serviceAccountKey.json의 project_id가 현재 Firestore 프로젝트와 같은지 확인하세요.")
        return
    except Exception as exc:
        print(f"[ERROR] 더미 데이터 생성 실패: {exc}")
        return

    print(f"더미 데이터 생성 완료: patients/{args.patient_id}/environment/main")
    print(f"그래프용 히스토리 생성 완료: patients/{args.patient_id}/environment_history ({len(points)}개)")
    for key, value in latest_data.items():
        print(f"- {key}: {value}")


if __name__ == "__main__":
    main()
