# 캐글 첫걸음

고등학생 눈높이로 데이터 분석, 머신러닝, 딥러닝을 배우는 캐글 입문 교재입니다.

**웹 교재: https://nabilera1.github.io/Kaggle-Knowhow/**

- 설치와 로그인 없이 브라우저에서 파이썬 코드를 고치고 실행할 수 있습니다.
- 수업마다 단답형 10문제(자동 채점)와 서술형 5문제(모범 답안과 채점 기준)가 있습니다.
- 진도와 점수를 볼 수 있고, 학생들의 점수 파일을 모아 학급 점수표를 만들 수 있습니다.

## 수업 목록

| 편 | 수업 | 배우는 것 | 자료 |
|---|---|---|---|
| 준비 | 데이터 분석 첫걸음 | 파이썬 기초, pandas, 그래프, 상관관계 | [웹](https://nabilera1.github.io/Kaggle-Knowhow/0-data/) / [노트북](notebooks/0_data_analysis.ipynb) |
| A | 타이타닉 생존자 예측 | 분류, 결정 트리, 과적합, 교차검증 | [웹](https://nabilera1.github.io/Kaggle-Knowhow/a-titanic/) / [노트북](notebooks/A_titanic.ipynb) |
| B | 집값 예측 | 회귀, RMSE, 로그 변환, 부스팅 | [웹](https://nabilera1.github.io/Kaggle-Knowhow/b-house/) / [노트북](notebooks/B_house_prices.ipynb) |
| C | 손글씨 숫자 인식 | 신경망, 경사 하강법, CNN, PyTorch | [웹](https://nabilera1.github.io/Kaggle-Knowhow/c-digits/) / [노트북](notebooks/C_digits_deep_learning.ipynb) |
| D | 스페이스십 타이타닉 | 특성 공학, 모델 비교와 조정 | 준비 중 |
| E | 재난 트윗 분류 | 자연어 처리 | 준비 중 |

## 수업 운영 예시 (50분 수업 16차시)

| 차시 | 범위 | 활동 |
|---|---|---|
| 1~4 | 준비편 | 표 다루기, 그래프, 심슨의 역설 토론, 나만의 분석 |
| 5~8 | A편 | 단서 찾기, 결정 트리, 과적합 실험, 캐글 첫 제출 |
| 9~12 | B편 | 오차 재기, 선형 회귀, 로그 변환, 모델 비교 |
| 13~16 | C편 | 뉴런과 신경망, 학습률 실험, 틀린 그림 살펴보기, PyTorch |

### 점수 확인

1. 학생이 **내 성적**에서 반과 이름을 적고 점수 파일을 저장해 제출합니다.
2. 선생님이 같은 페이지의 **학급 점수 모아보기**에서 파일을 한꺼번에 고르면 표가 만들어지고, 엑셀용 파일로 저장할 수 있습니다.

점수는 서버로 보내지 않고 각자의 브라우저에만 저장됩니다. 여러 명이 함께 쓰는 컴퓨터에서는 수업이 끝날 때 점수 파일을 저장한 뒤 **내 기록 지우기**를 누르세요.

## 노트북으로 실습하기

- **캐글:** 노트북을 내려받아 캐글의 새 노트북에서 File 메뉴의 Import Notebook으로 열고, Add Input에서 해당 대회를 추가합니다.
- **내 컴퓨터:** `pip install pandas matplotlib scikit-learn jupyter`를 실행하고 [data 폴더 안내](data/README.md)대로 데이터를 넣습니다. C편 끝부분에는 `torch`도 필요합니다.

## 폴더 구성

| 폴더 | 내용 |
|---|---|
| `docs/` | 웹 교재 (GitHub Pages) |
| `notebooks/` | 실습 노트북 |
| `data/` | 데이터를 넣는 곳 |
| `tools/` | 교재 원고와 만드는 프로그램 |

## 데이터 출처

- Palmer Penguins: Horst, Hill, Gorman (CC0)
- Titanic, House Prices, Digit Recognizer: Kaggle 대회. 웹 실습에서는 GitHub에 공개된 사본을 불러옵니다.
- 손글씨 숫자: scikit-learn에 들어 있는 UCI 자료, MNIST
