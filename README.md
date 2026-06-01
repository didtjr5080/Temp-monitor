# Patient Environment Monitor

PyQt6와 Firebase Firestore를 사용하는 환자 환경 모니터링 데스크톱 프로그램입니다. Arduino Uno와 DHT11 센서, Android 앱, Firestore로 이어지는 전체 흐름 중에서 이 프로젝트는 로컬 PC에서 실행되는 PyQt6 모니터링 프로그램만 구현합니다.

## 1. 프로젝트 개요

이 프로그램은 Firestore의 환자별 환경 문서를 읽어 현재 온도, 현재 습도, 설정 온도, 설정 습도, 디바이스 ID, 마지막 업데이트 시간을 표시합니다.

## 2. 전체 시스템 흐름

1. Arduino Uno가 DHT11 온습도 센서 값을 측정합니다.
2. Arduino가 Bluetooth Serial로 Android 앱에 값을 전송합니다.
3. Android 앱이 Firestore에 현재 온습도와 설정 온습도를 업로드합니다.
4. PyQt6 프로그램이 Firestore에서 데이터를 읽어 화면에 표시합니다.

## 3. PyQt6 프로그램 역할

- Firestore에서 환자 ID 목록 불러오기
- 환자 ID 선택
- 별도 환자 관리 페이지에서 환자 추가, 수정, 삭제
- Firestore 문서 조회
- 현재 온습도와 설정 온습도 표시
- 온도 차이와 습도 차이 계산
- 최근 조회 데이터의 온도/습도 그래프 표시
- Firestore 변경 사항을 실시간으로 화면과 그래프에 반영
- 정상 범위 또는 조절 필요 상태 표시
- 3초 간격 자동 새로고침
- Firebase 연결 없이 샘플 데이터 표시

## 4. Firestore 데이터 구조

문서 경로:

```text
patients/{patientId}/environment/main
```

예시:

```text
patients/patient_001/environment/main
```

필드:

| 필드명 | 타입 | 설명 |
| --- | --- | --- |
| currentTemp | number | 현재 온도 |
| currentHumid | number | 현재 습도 |
| targetTemp | number | 설정 온도 |
| targetHumid | number | 설정 습도 |
| deviceId | string | Arduino 또는 Android 장치 ID |
| updatedAt | timestamp | 마지막 업데이트 시간 |

예시 데이터:

```json
{
  "currentTemp": 24.0,
  "currentHumid": 48.0,
  "targetTemp": 25.0,
  "targetHumid": 50.0,
  "deviceId": "arduino_uno_01",
  "updatedAt": "serverTimestamp"
}
```

## 5. 파일 구조

```text
pyqt_monitor/
  main.py
  create_dummy_data.py
  requirements.txt
  serviceAccountKey.example.json
  README.md
```

실제 Firebase 비공개 키 파일은 `serviceAccountKey.json` 이름으로 `pyqt_monitor` 폴더 안에 직접 배치해야 합니다. 이 파일은 저장소나 외부에 공개하지 마세요.

## 6. 설치 방법

Windows PowerShell 기준:

```powershell
cd pyqt_monitor
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 7. Firebase Admin SDK 키 발급 방법

1. Firebase Console에 접속합니다.
2. 사용할 Firebase 프로젝트를 선택합니다.
3. 프로젝트 설정으로 이동합니다.
4. 서비스 계정 탭을 엽니다.
5. Firebase Admin SDK 섹션을 확인합니다.
6. 새 비공개 키 생성을 클릭합니다.
7. 다운로드한 JSON 파일 이름을 `serviceAccountKey.json`으로 변경합니다.
8. `pyqt_monitor` 폴더 안에 배치합니다.

## 8. serviceAccountKey.json 배치 방법

`serviceAccountKey.example.json`은 형식 참고용 파일입니다. 이 파일을 `serviceAccountKey.json`으로 복사한 뒤 실제 Firebase Admin SDK 키 내용으로 교체하거나, Firebase Console에서 받은 파일을 바로 `serviceAccountKey.json`으로 이름 변경해서 사용하세요.

```text
pyqt_monitor/serviceAccountKey.json
```

파일이 없어도 프로그램은 종료되지 않습니다. Firebase 조회는 실패하지만 샘플 데이터 표시는 사용할 수 있습니다.

## 9. 실행 방법

```powershell
cd pyqt_monitor
.venv\Scripts\activate
python main.py
```

## 10. 사용 방법

1. 프로그램 실행 후 Firestore의 `patients` 컬렉션에서 환자 ID 목록이 자동으로 불러와집니다.
2. 환자 ID 목록에서 `patient_001` 같은 값을 선택합니다.
3. 조회 버튼을 누릅니다.
4. Firestore 문서가 있으면 현재 온도, 현재 습도, 설정 온도, 설정 습도, 차이 값, 디바이스 ID, 마지막 업데이트 시간이 표시됩니다.
5. 조회된 값은 최근 30개까지 그래프에 누적되어 온도와 습도 변화를 보여줍니다.
6. 선택된 환자의 Firestore 값이 바뀌면 화면과 그래프에 실시간으로 반영됩니다.
7. 자동 새로고침을 체크하면 3초마다 같은 환자 ID로 다시 조회합니다.

## 11. 환자 관리

상단의 `환자 관리` 페이지에서 환자를 추가, 수정, 삭제할 수 있습니다.

### 환자 추가

1. 새 환자 ID를 입력합니다.
2. 디바이스 ID와 초기 현재/설정 온습도 값을 입력합니다.
3. `환자 생성` 버튼을 누릅니다.
4. Firestore에 부모 환자 문서와 초기 환경 문서가 생성됩니다.

생성 경로:

```text
patients/{patientId}
patients/{patientId}/environment/main
```

### 환자 수정

1. 관리할 환자를 선택합니다.
2. 환자 ID, 디바이스 ID, 현재/설정 온습도 값을 수정합니다.
3. `환자 수정` 버튼을 누릅니다.

환자 ID를 바꾸면 새 환자 문서로 복사한 뒤 기존 환자 문서를 삭제합니다.

### 환자 삭제

1. 관리할 환자를 선택합니다.
2. `환자 삭제` 버튼을 누릅니다.
3. 확인창에서 삭제를 승인합니다.

삭제 시 아래 문서를 함께 삭제합니다.

```text
patients/{patientId}
patients/{patientId}/environment/main
patients/{patientId}/environment_history/*
```

## 12. Firestore 더미 데이터 생성

테스트용 Firestore 문서를 만들려면 `serviceAccountKey.json`을 `pyqt_monitor` 폴더에 둔 뒤 아래 명령을 실행합니다.

```powershell
cd pyqt_monitor
.venv\Scripts\activate
python create_dummy_data.py
```

기본 경로는 다음과 같습니다.

```text
patients/patient_001/environment/main
```

다른 환자 ID로 만들고 싶으면 `--patient-id` 옵션을 사용합니다.

```powershell
python create_dummy_data.py --patient-id sample_patient
```

그래프 확인용 랜덤 데이터를 더 많이 만들고 싶으면 `--count` 옵션을 사용합니다.

```powershell
python create_dummy_data.py --patient-id patient_001 --count 30
```

이 명령은 최신값 문서와 그래프용 히스토리 문서를 함께 생성합니다.

```text
patients/patient_001/environment/main
patients/patient_001/environment_history/sample_001 ... sample_030
```

## 13. 샘플 데이터 버튼

`샘플 데이터 표시` 버튼은 Firestore 연결 없이 화면 테스트를 할 수 있도록 고정 샘플 값을 표시합니다.

샘플 값:

```text
patientId: sample_patient
currentTemp: 24.0
currentHumid: 48.0
targetTemp: 25.0
targetHumid: 50.0
deviceId: sample_device
updatedAt: 현재 로컬 시간
```

## 14. 자동 새로고침

자동 새로고침 체크박스를 켜면 `QTimer`가 3초마다 현재 선택된 환자 ID를 조회합니다. 환자 ID가 선택되지 않았거나 Firestore 오류가 발생해도 프로그램은 종료되지 않고 상태 메시지와 로그에 오류를 표시합니다.

## 15. 오류 해결법

| 오류 | 원인 | 해결 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'PyQt6'` | PyQt6 미설치 | `pip install -r requirements.txt` 실행 |
| `ModuleNotFoundError: No module named 'firebase_admin'` | firebase-admin 미설치 | `pip install -r requirements.txt` 실행 |
| `serviceAccountKey.json 파일을 찾을 수 없습니다.` | 인증 키 파일 없음 | Firebase Admin SDK 키를 받아 `pyqt_monitor` 폴더에 배치 |
| Firebase 초기화 실패 | 키 파일 형식 오류 또는 권한 문제 | 키 파일을 다시 다운로드하고 프로젝트가 맞는지 확인 |
| Firestore 권한 오류 | 서비스 계정 권한 부족 | Firebase IAM 및 Firestore 권한 확인 |
| Firestore 문서가 없습니다. | 경로에 문서 없음 | `patients/{patientId}/environment/main` 문서 생성 |
| 환자 ID를 선택하세요. | 환자 선택 없음 | 환자 목록에서 ID 선택 후 조회 |
| 네트워크 연결 오류 | 인터넷 또는 Firebase 연결 실패 | 네트워크 상태 확인 |
| timestamp 변환 오류 | 지원하지 않는 시간 형식 | Firestore timestamp 또는 문자열 사용 |
| 값이 숫자가 아님 | 온습도 필드 타입 오류 | Firestore 필드를 number 타입으로 저장 |

## 16. 확장 아이디어

- 여러 환자 목록을 테이블로 표시
- Firestore 실시간 리스너 적용
- 온도와 습도 변화 그래프 추가
- 경고 상태일 때 알림음 또는 데스크톱 알림 추가
- 설정 온습도를 GUI에서 수정해 Firestore에 저장
- 날짜별 로그 저장 및 CSV 내보내기
