# TouchFree

RGB 손금과 NIR 손바닥 정맥을 결합해 두 입력의 임베딩으로 손바닥을 비교하는 건양대학교 의료IT공학과 3학년 1학기 팀 설계 프로젝트입니다. 단일모달 Lap-Corps NIR 연구에서 시작해 RGB·NIR 특징 융합과 Gradio 검토 화면으로 확장했습니다.

## 구현 범위

- 조민수 · NIR ROI·전처리 및 인식 파이프라인, Dual-Stream ResNet18, ElasticFace 학습, open-set 평가, Gradio UI 연결.
- 팀원 · RGB 손금 인식 모듈 및 해당 학습 결과. 이 저장소의 UI에는 RGB 추론에 필요한 구조와 전처리가 포함되며 별도의 RGB 학습 원본은 제공되지 않습니다.

~~~mermaid
flowchart LR
    R["RGB 손금 · ResNet18"] --> C["특징 연결"]
    N["NIR 정맥 · ResNet18"] --> C
    C --> E["512차원 임베딩"]
    E --> S["코사인 유사도"]
    E --> H["ElasticFace · 학습"]
~~~

## 데이터 분할과 결과

| 항목 | 공개 코드에서 확인한 범위 |
| --- | --- |
| Test 인원 분리 | 멀티모달 노트북의 open-set 모드는 인원 ID로 Test를 떼고 남은 인원의 pair를 Train/Val로 나눕니다. |
| Train/Val 한계 | 기본 cross pairing은 원본 RGB 또는 NIR 이미지 한 장을 여러 pair에 재사용합니다. pair를 섞어 분할하므로 원본 이미지가 Train/Val 양쪽에 들어갈 수 있습니다. 향후 평가는 페어 생성 전에 원본 이미지·세션 단위로 나눠야 합니다. |
| 역사적 결과 | 기존 README와 모델 설정에 EER **5.42%**, ROC AUC **0.990**이 기록되어 있습니다. 원본 평가 출력·데이터·체크포인트가 없어 수치 재계산과 설계 전체의 데이터 독립성 검증은 진행하지 못했습니다. |

## 실행 환경

Python 3.11 가상환경을 사용합니다. UI와 학습을 모두 사용할 경우 `requirements.txt`, 학습만 할 경우 `requirements-training.txt`를 선택합니다. GPU는 설치하는 PyTorch·torchvision 배포의 CUDA 지원 조합에 따릅니다.

**Windows PowerShell**

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:TOUCHFREE_RGB_MODEL_PATH = "C:\private\models\openset_model_seed3.pt"
$env:TOUCHFREE_MODEL_PATH = "C:\private\models\best_open_elasticface.pth"
$env:TOUCHFREE_RGB_DIR = "C:\private\data\overlay_rgb"
$env:TOUCHFREE_NIR_DIR = "C:\private\data\nir_frangi_final"
.\.venv\Scripts\python.exe UI/TouchFree_palm_ui_v5.py
~~~

**Linux**

~~~bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
export TOUCHFREE_RGB_MODEL_PATH=/private/models/openset_model_seed3.pt
export TOUCHFREE_MODEL_PATH=/private/models/best_open_elasticface.pth
export TOUCHFREE_RGB_DIR=/private/data/overlay_rgb
export TOUCHFREE_NIR_DIR=/private/data/nir_frangi_final
.venv/bin/python UI/TouchFree_palm_ui_v5.py
~~~

UI를 시작하려면 RGB 체크포인트가 필요합니다. 호환 체크포인트는 `TOUCHFREE_RGB_MODEL_PATH`로 지정합니다. 멀티모달 체크포인트를 생략하면 RGB+NIR 판별은 사용할 수 없습니다. RGB 일괄 등록용 전처리 결과의 별도 경로는 `TOUCHFREE_RGB_PREPROC_DIR`입니다. RGB+NIR 탭은 NIR 카메라 대신 준비된 로컬 데이터에서 샘플을 조회합니다. 체크포인트와 등록 DB는 출처를 확인한 로컬 파일만 사용하고 등록 이미지·임베딩은 커밋에 포함하지 않습니다. 패키지 목록과 경로 테스트는 제공하며, 학습·화면의 종단 간 실행에는 모델과 권한 있는 데이터가 필요합니다.

## 학습 코드

- [NIR ROI](training/roi.ipynb) → [CLAHE·Frangi](training/preprocessing.ipynb) → [NIR 단일모달 비교](training/DB_Vein_resnet18_openset.py). 승인된 NIR 작업 디렉터리는 `DESIGN_DATA_ROOT`로 지정합니다.
- [RGB+NIR 노트북](training/Multimodal_elasticface_m_0.5.ipynb)은 `DESIGN_RGB_DIR`·`DESIGN_NIR_DIR`에서 동일 ID의 입력을 짝지어 학습합니다. UI용 환경변수와 용도가 다릅니다.
- [Gradio 진입점](UI/TouchFree_palm_ui_v5.py) · [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python)

루트에서 `python -m unittest discover -s tests -v`로 모델·데이터 없이 경로 우선순위를 검사할 수 있습니다.
