# 0. 오늘의 항로

1912년 4월, 영국에서 뉴욕으로 가던 타이타닉호가 빙산에 부딪혀 가라앉았어요. 많은 사람이 목숨을 잃었지만, 누가 살아남았는지가 완전히 우연은 아니었습니다.

이 문제의 질문은 하나예요. **"승객의 정보만 보고, 그 사람이 살아남았는지 맞힐 수 있을까?"**

우리는 아래 순서로 갑니다. 중간에 길을 잃으면 이 그림으로 돌아오세요.

@@fig flow | 캐글 문제를 푸는 큰 흐름. 다른 문제를 풀 때도 이 여섯 단계는 거의 그대로예요.

:::concept 캐글(Kaggle)이란?
데이터로 푸는 문제를 모아 둔 사이트예요. 문제와 데이터를 받아서 답을 예측하고, 답안 파일을 올리면 자동으로 채점해 줍니다. 타이타닉은 캐글이 입문자에게 권하는 연습 문제라서 마감이 없어요.
:::

:::concept 머신러닝이란?
사람이 규칙을 직접 적어 주는 대신, **예시를 많이 보여 주고 컴퓨터가 규칙을 찾게 하는 방법**이에요.

- 보통 프로그램: "요금이 50보다 크면 생존이라고 답해"라고 사람이 규칙을 적는다.
- 머신러닝: 승객 891명의 정보와 결과를 보여 주고, 규칙은 컴퓨터가 찾는다.
:::

# 1. 문제와 데이터 이해하기

캐글에서 받는 파일은 세 개예요.

| 파일 | 들어 있는 것 | 비유 |
|---|---|---|
| `train.csv` | 승객 891명의 정보 + **생존 여부** | 답이 적힌 문제집 |
| `test.csv` | 승객 418명의 정보 (생존 여부 없음) | 답이 없는 시험지 |
| `gender_submission.csv` | 제출 파일 예시 | 답안지 견본 |

@@fig traintest | 문제집(train)으로 공부하고, 시험지(test)의 물음표를 채워서 냅니다.

채점 기준은 **정확도(accuracy)**예요. 100명 중 78명을 맞히면 0.78점입니다.

각 열(세로줄)의 뜻은 다음과 같아요.

| 열 이름 | 뜻 | 예 |
|---|---|---|
| `Survived` | 생존 여부 (**맞혀야 하는 답**) | 1 = 생존, 0 = 사망 |
| `Pclass` | 객실 등급 | 1, 2, 3등석 |
| `Sex` | 성별 | male, female |
| `Age` | 나이 | 22 |
| `SibSp` | 함께 탄 형제자매·배우자 수 | 1 |
| `Parch` | 함께 탄 부모·자녀 수 | 0 |
| `Fare` | 요금 | 7.25 |
| `Cabin` | 객실 번호 | C85 |
| `Embarked` | 탄 항구 | S, C, Q |

`PassengerId`(승객 번호), `Name`(이름), `Ticket`(표 번호)도 있지만 오늘은 쓰지 않아요.

:::concept 특성(feature)과 정답(target)
맞히는 데 쓰는 단서를 **특성**, 맞혀야 하는 값을 **정답(타깃)**이라고 해요.

**다른 예:** "공부 시간, 수면 시간, 결석 횟수로 시험 점수를 예측한다"면 앞의 세 개가 특성, 시험 점수가 정답이에요.
:::

:::concept 분류와 회귀
정답이 **종류**면 분류, **숫자의 크기**면 회귀라고 해요. 타이타닉은 생존과 사망 둘 중 하나를 고르니까 분류 문제입니다.

**다른 예:** 스팸 메일인지 아닌지 → 분류. 내일 기온이 몇 도인지 → 회귀.
:::

# 2. 데이터 불러오기

먼저 필요한 도구를 꺼냅니다. `import`는 "다른 사람이 만들어 둔 도구 상자를 가져온다"는 뜻이에요.

```python run
import pandas as pd               # 표를 다루는 도구
import matplotlib.pyplot as plt   # 그래프를 그리는 도구
```

`as pd`는 별명을 붙인 거예요. 매번 `pandas`라고 쓰기 길어서 `pd`로 줄여 부릅니다.

이제 파일을 읽을 차례예요. 파일 위치가 캐글과 내 컴퓨터에서 서로 달라서, 두 곳을 모두 찾아보는 작은 함수를 만들었어요. 이 칸은 지금 다 이해하지 못해도 괜찮아요.

```python run
from pathlib import Path

def find_file(folder, name):
    """캐글 폴더와 내 컴퓨터의 data 폴더에서 파일을 찾아 줍니다."""
    for base in ["/kaggle/input", "data", "../data"]:
        if Path(base).exists():
            for p in sorted(Path(base).rglob(name)):
                if folder in str(p):
                    return p
    raise FileNotFoundError(f"data/{folder} 폴더에 {name} 파일을 넣어 주세요.")

train = pd.read_csv(find_file("titanic", "train.csv"))
test = pd.read_csv(find_file("titanic", "test.csv"))

print("train 크기:", train.shape)
print("test 크기:", test.shape)
```

`shape`는 (행 개수, 열 개수)예요. train이 열 하나 더 많죠? 그 하나가 바로 정답인 `Survived`입니다.

```python run
train.head()
```

`head()`는 맨 위 5줄만 보여 줘요. 표를 열면 가장 먼저 하는 습관으로 만들어 두세요. `NaN`은 "값이 비어 있다"는 표시예요.

:::concept 데이터프레임(DataFrame)
pandas에서 표를 부르는 이름이에요. 엑셀 시트와 비슷합니다. **행은 한 사람, 열은 한 가지 정보**예요.
:::

작은 표를 직접 만들어 보면 훨씬 빨리 익숙해져요. 매점 판매표로 연습해 봅시다.

```python run
# 추가 예제: 매점 판매표
snack = pd.DataFrame({
    "간식": ["빵", "우유", "김밥", "젤리"],
    "가격": [1500, 1200, 3000, 1000],
    "판매량": [30, 45, 12, 50],
})
snack
```

```python run
print(snack["가격"])                  # 열 하나 꺼내기
print(snack[snack["가격"] >= 1500])   # 조건에 맞는 행만 꺼내기
print("평균 가격:", snack["가격"].mean())
```

대괄호 안에 **열 이름**을 넣으면 그 열이, **조건**을 넣으면 조건에 맞는 행이 나와요. 이 두 가지만 알아도 많은 걸 할 수 있습니다.

:::try 직접 해보기
1. `snack`에서 판매량이 40 이상인 간식만 꺼내 보세요.
2. `train`에서 나이(`Age`)의 평균을 구해 보세요.
---
```python answer
print(snack[snack["판매량"] >= 40])
print(train["Age"].mean())
```
1번은 우유와 젤리가 나오고, 2번은 약 29.7세가 나와요.
:::

# 3. 그래프로 단서 찾기

모델을 만들기 전에 **어떤 정보가 생존과 관련 있는지** 눈으로 확인합니다. 먼저 전체 생존율부터 볼게요.

```python run
print(train["Survived"].value_counts())
print("전체 생존율:", round(train["Survived"].mean(), 3))
```

`Survived`는 0 아니면 1이죠. 그래서 **평균을 내면 그대로 생존율**이 돼요. 1, 0, 0, 1이라면 평균은 0.5, 생존율 50%와 같습니다.

이제 성별로 나눠 볼게요.

```python run
train.groupby("Sex")["Survived"].mean()
```

:::concept groupby: 끼리끼리 묶어서 계산하기
"성별로 묶고 → 생존 열을 골라 → 평균을 낸다"를 한 줄로 쓴 거예요. 왼쪽에서 오른쪽으로 읽으면 됩니다.
:::

```python run
# 추가 예제: 반별 평균 점수
score = pd.DataFrame({
    "반": ["1반", "1반", "2반", "2반", "2반"],
    "점수": [80, 90, 70, 75, 95],
})
score.groupby("반")["점수"].mean()
```

1반은 (80+90)÷2 = 85, 2반은 (70+75+95)÷3 = 80. 손으로 계산한 값과 같죠?

숫자보다 그림이 빨라요. 성별과 객실 등급을 나란히 그려 봅시다. 그래프 글자는 어떤 컴퓨터에서도 깨지지 않도록 영어로 썼어요.

```python run alt=성별과 객실 등급별 생존율 막대그래프
def rate_bar(ax, rates, title):
    """생존율 막대그래프를 그려 주는 함수"""
    bars = ax.bar(rates.index.astype(str), rates.values, width=0.55, color="#257de0")
    ax.bar_label(bars, labels=[f"{v:.0%}" for v in rates.values], padding=3)
    ax.set_ylim(0, 1)
    ax.set_title(title)
    ax.set_ylabel("Survival rate")
    ax.spines[["top", "right"]].set_visible(False)

fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
rate_bar(axes[0], train.groupby("Sex")["Survived"].mean(), "By sex")
rate_bar(axes[1], train.groupby("Pclass")["Survived"].mean(), "By ticket class")
plt.tight_layout()
plt.show()
```

**그래프 읽기:** 여성은 약 74%, 남성은 약 19%가 살아남았어요. 1등석은 63%, 3등석은 24%입니다. 성별과 객실 등급은 아주 강한 단서네요.

나이는 어떨까요? 나이는 값이 다양하니까 구간으로 나눠서 봅니다.

```python run alt=나이 구간별 생존율 막대그래프
age_group = pd.cut(train["Age"], bins=[0, 10, 20, 30, 40, 50, 60, 80],
                   labels=["0-10", "11-20", "21-30", "31-40", "41-50", "51-60", "61-80"])
fig, ax = plt.subplots(figsize=(8, 3.6))
rate_bar(ax, train.groupby(age_group, observed=True)["Survived"].mean(), "By age group")
plt.show()
```

**그래프 읽기:** 10세 이하 어린이의 생존율이 눈에 띄게 높아요. "여성과 어린이 먼저"라는 구조 원칙의 흔적을 데이터에서 볼 수 있습니다.

:::warn 관련이 있다 ≠ 원인이다
1등석 승객이 많이 살았다고 해서 "비싼 표가 사람을 살렸다"고 바로 말할 수는 없어요. 1등석이 구명보트에서 가까웠을 수도 있고, 다른 이유가 섞였을 수도 있죠. 데이터는 **관련이 있다**까지만 알려 줍니다.
:::

:::try 직접 해보기
1. 항구(`Embarked`)별 생존율을 구해 보세요. 어느 항구가 가장 높나요?
2. `groupby(["Sex", "Pclass"])`처럼 두 가지로 묶으면 어떻게 될까요?
---
```python answer
print(train.groupby("Embarked")["Survived"].mean())
print(train.groupby(["Sex", "Pclass"])["Survived"].mean())
```
1번은 C(셰르부르)가 약 55%로 가장 높아요. 2번을 보면 1등석 여성은 약 97%, 3등석 남성은 약 14%예요. 두 단서를 합치니 차이가 훨씬 뚜렷해졌습니다.
:::

# 4. 빈칸 채우기

실제 데이터에는 빈칸이 많아요. 이런 빈칸을 **결측치**라고 합니다. 얼마나 비어 있는지 세어 봅시다.

```python run
pd.DataFrame({"train": train.isna().sum(), "test": test.isna().sum()})
```

`isna()`는 "비어 있니?"라고 묻고, `sum()`은 그 개수를 세요. test에는 원래 `Survived`가 없어서 그 칸은 `NaN`으로 나옵니다.

- `Age`: train에서 177명이 비었어요. 중요한 단서라 **채워서 쓰겠습니다.**
- `Cabin`: 891명 중 687명이 비었어요. 너무 많이 비어서 **오늘은 쓰지 않아요.**
- `Fare`: test에서 1명이 비었어요. 역시 채웁니다.

@@fig fill | 빈칸을 중앙값으로 채우면 컴퓨터가 계산할 수 있는 표가 돼요.

:::concept 평균과 중앙값
빈칸은 보통 "가장 무난한 값"으로 채워요. **중앙값**은 크기순으로 줄을 세웠을 때 한가운데 있는 값입니다. 엄청 크거나 작은 값이 섞여 있어도 잘 흔들리지 않아요.
:::

```python run
# 추가 예제: 친구 5명의 용돈(만 원). 한 명만 아주 많아요.
money = pd.Series([3, 4, 5, 6, 100])
print("평균:", money.mean())
print("중앙값:", money.median())
```

평균 23.6만 원은 다섯 명 중 누구와도 비슷하지 않죠? 중앙값 5만 원이 "보통 친구"를 훨씬 잘 나타냅니다.

:::try 생각해 보기
빈칸이 있는 사람을 그냥 표에서 지워 버리면 안 될까요?
---
`Age`가 빈 사람만 지워도 train에서 177명, 약 20%의 자료를 잃어요. 게다가 test의 승객은 지울 수 없습니다. 418명 모두의 답을 내야 하니까요.
:::

# 5. 컴퓨터가 읽는 표로 바꾸기

모델은 계산기와 같아서 `male`, `female` 같은 글자를 계산하지 못해요. 숫자로 바꿔 줍니다.

```python run
# 추가 예제: map은 "이 값은 저 값으로" 바꿔 주는 번역표
size = pd.Series(["S", "L", "M", "S"])
size.map({"S": 1, "M": 2, "L": 3})
```

그리고 단서를 하나 새로 만들 거예요. 형제·배우자 수와 부모·자녀 수를 더하고 자기 자신 1명을 더하면 **가족 크기**가 됩니다.

:::concept 특성 공학(feature engineering)
있는 정보로 더 쓸모 있는 단서를 만드는 일이에요. 캐글에서 점수 차이를 만드는 중요한 기술입니다.

**다른 예:** 키와 몸무게로 BMI를 만들기, 날짜로 "주말인지"를 만들기.
:::

train과 test를 **똑같은 방법으로** 다듬어야 하니까 함수로 만들어요. 함수는 여러 줄의 일을 이름 하나로 묶어 둔 거예요.

```python run
age_median = train["Age"].median()     # 28.0
fare_median = train["Fare"].median()   # 약 14.45

def make_features(df):
    X = pd.DataFrame()
    X["Pclass"] = df["Pclass"]
    X["Sex"] = df["Sex"].map({"male": 0, "female": 1})
    X["Age"] = df["Age"].fillna(age_median)
    X["Fare"] = df["Fare"].fillna(fare_median)
    X["FamilySize"] = df["SibSp"] + df["Parch"] + 1
    return X

X = make_features(train)      # 단서
y = train["Survived"]         # 정답
X_test = make_features(test)  # 시험지의 단서

print("남은 빈칸:", X.isna().sum().sum(), X_test.isna().sum().sum())
X.head()
```

:::warn test의 빈칸도 train의 중앙값으로 채워요
시험지를 미리 보고 공부하면 안 되는 것처럼, 채울 값도 train에서만 구합니다. 모르는 데이터의 정보가 공부에 섞이는 것을 **데이터 누수(leakage)**라고 해요.
:::

:::try 직접 해보기
가족 크기별 생존율을 구해 보세요. 혼자 탄 사람과 4인 가족 중 누가 더 많이 살았을까요?
---
```python answer
print(train.groupby(X["FamilySize"])["Survived"].agg(["mean", "count"]).round(2))
```
혼자 탄 사람은 약 30%, 4명 가족은 약 72%예요. 그런데 5명을 넘으면 다시 뚝 떨어집니다. 다만 4명 가족은 29명뿐이라 숫자를 조심해서 봐야 해요.
:::

# 6. 연습 시험 준비하기

모델이 잘하는지 어떻게 알까요? 이미 푼 문제로 시험을 보면 답을 외운 것인지 이해한 것인지 구별할 수 없어요. 그래서 답을 아는 891명 중 일부를 **숨겨 두었다가** 연습 시험으로 씁니다.

@@fig split | 712명으로 공부하고, 숨겨 둔 179명으로 연습 시험을 봅니다.

```python run
from sklearn.model_selection import train_test_split

X_train, X_valid, y_train, y_valid = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

print("공부용:", len(X_train), "명 / 연습 시험용:", len(X_valid), "명")
```

- `test_size=0.2`: 20%를 연습 시험용으로 떼어 놓기
- `random_state=42`: 섞는 방법을 고정해서, 다시 실행해도 같은 결과가 나오게 하기 (숫자는 아무거나 괜찮아요)
- `stratify=y`: 두 묶음의 생존 비율을 비슷하게 맞추기

모델을 만들기 전에 **기준 점수**도 정해 둡시다. "여성은 모두 생존, 남성은 모두 사망"이라고만 답하면 몇 점일까요?

```python run
baseline = (X_valid["Sex"] == y_valid).mean()
print("기준 점수:", round(baseline, 3))
```

:::concept 기준 모델(baseline)
아주 단순한 방법의 점수예요. 복잡한 모델이 이것도 못 이기면 쓸 이유가 없겠죠. 앞으로 만드는 모델은 0.777을 넘어야 합니다.
:::

# 7. 첫 모델: 결정 트리

**결정 트리**는 스무고개처럼 질문을 이어 가며 답을 찾는 모델이에요.

@@fig tree | 우산을 챙길지 정하는 결정 트리. 질문을 따라 내려가면 답이 나와요.

우산 트리는 사람이 만들었지만, 머신러닝에서는 **어떤 질문을 어떤 순서로 할지 컴퓨터가 데이터를 보고 정해요.** 생존자와 사망자를 가장 깔끔하게 나누는 질문부터 고릅니다.

scikit-learn(사이킷런)으로 모델을 쓰는 방법은 항상 세 단계예요. **만들기 → `fit`(공부) → `predict`(예측)**

```python run
from sklearn.tree import DecisionTreeClassifier, plot_tree

tree = DecisionTreeClassifier(max_depth=3, random_state=42)  # 1. 만들기
tree.fit(X_train, y_train)                                   # 2. 공부하기
pred = tree.predict(X_valid)                                 # 3. 예측하기

print("맞힌 비율:", round((pred == y_valid).mean(), 3))
```

기준 점수 0.777을 넘었어요! 이 모델이 만든 질문을 그림으로 볼까요?

```python run alt=깊이 3 결정 트리 그림
fig, ax = plt.subplots(figsize=(20, 9))
plot_tree(tree, feature_names=list(X.columns), class_names=["Died", "Survived"],
          filled=True, impurity=False, proportion=True, rounded=True, fontsize=11, ax=ax)
plt.show()
```

**그림 읽기:** 맨 위 첫 질문이 `Sex <= 0.5`예요. 남성을 0, 여성을 1로 바꿨으니 "남성인가요?"라는 뜻입니다. 그렇다면 왼쪽, 아니면 오른쪽으로 내려가요. 우리가 3단계에서 찾은 가장 강한 단서를 컴퓨터도 똑같이 골랐네요.

```python run
# 추가 예제: 공부 시간과 수면 시간으로 합격을 맞히는 아주 작은 트리
study = pd.DataFrame({"공부시간": [1, 2, 3, 6, 7, 8], "수면시간": [8, 5, 7, 6, 8, 7]})
result = [0, 0, 0, 1, 1, 1]   # 0 = 불합격, 1 = 합격

mini = DecisionTreeClassifier(random_state=0).fit(study, result)
new_student = pd.DataFrame({"공부시간": [5], "수면시간": [6]})
print("예측:", mini.predict(new_student))
```

공부시간 3과 6 사이를 경계로 배웠기 때문에, 5시간 공부한 학생은 1(합격)로 예측했어요.

# 8. 너무 외우면 안 돼요: 과적합

질문을 더 많이 하면 점수가 계속 오를까요? 트리의 깊이(`max_depth`)를 1부터 15까지 바꿔 봅시다.

```python run alt=트리 깊이에 따른 정확도 선그래프
depths = list(range(1, 16))
train_scores, valid_scores = [], []

for d in depths:
    model = DecisionTreeClassifier(max_depth=d, random_state=42).fit(X_train, y_train)
    train_scores.append(model.score(X_train, y_train))   # 공부한 문제의 점수
    valid_scores.append(model.score(X_valid, y_valid))   # 처음 보는 문제의 점수

fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(depths, train_scores, lw=2, marker="o", color="#f47230", label="Seen (train)")
ax.plot(depths, valid_scores, lw=2, marker="o", color="#257de0", label="New (validation)")
ax.set_xlabel("Tree depth")
ax.set_ylabel("Accuracy")
ax.set_ylim(0.7, 1.0)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False)
plt.show()
```

**그래프 읽기:** 주황색(이미 본 문제)은 계속 올라가 96%까지 갑니다. 하지만 파란색(처음 보는 문제)은 75~82% 사이에서 오르내릴 뿐 주황색을 따라가지 못해요.

:::concept 과적합(overfitting)
공부한 데이터를 **이해하지 않고 외워 버린 상태**예요. 기출문제 답은 전부 외웠는데 숫자만 바꾼 문제는 못 푸는 것과 같습니다. 두 선이 크게 벌어지면 과적합을 의심하세요.
:::

여기서 `for`는 "목록에 있는 것을 하나씩 꺼내며 반복하라"는 뜻이에요.

```python run
# 추가 예제: 반복문
squares = []
for n in [1, 2, 3, 4]:
    squares.append(n * n)   # append는 목록 끝에 붙이기
print(squares)
```

:::try 생각해 보기
깊이 1인 트리는 두 점수가 거의 같아요. 그럼 깊이 1이 가장 좋은 모델일까요?
---
아니에요. 두 점수가 모두 약 0.78로 낮습니다. 질문을 한 번밖에 못 해서 덜 배운 상태인데, 이것을 **과소적합(underfitting)**이라고 해요. 너무 단순하지도, 너무 복잡하지도 않은 중간을 찾는 것이 중요합니다.
:::

# 9. 여럿이 투표하기: 랜덤 포레스트

트리 하나는 실수하기 쉬워요. 그래서 **조금씩 다르게 공부한 트리 200그루가 의견을 모으게** 합니다. 나무(트리)가 모여 숲(포레스트)이 되는 거죠.

@@fig forest | 한 그루가 틀려도 여럿이 의견을 모으면 바로잡을 수 있어요.

:::concept 앙상블(ensemble)
여러 모델의 의견을 합치는 방법이에요. 랜덤 포레스트는 트리마다 서로 다른 승객과 단서를 보여 줘서, 모두가 똑같은 실수를 하지 않게 만듭니다.
:::

```python run
from sklearn.ensemble import RandomForestClassifier

forest = RandomForestClassifier(n_estimators=200, max_depth=5, random_state=42)
forest.fit(X_train, y_train)
print("랜덤 포레스트:", round(forest.score(X_valid, y_valid), 3))
```

모델을 바꿔도 사용법은 `fit`과 `predict` 그대로예요. `score`는 예측과 채점을 한 번에 해 줍니다.

그런데 이상하죠? 여럿이 투표했는데 **0.788로, 트리 하나의 0.804보다 오히려 낮아요.** 랜덤 포레스트가 더 나쁜 모델일까요? 아직 모릅니다. 179명 중 세 명만 더 맞히거나 틀려도 0.017이 달라지거든요.

## 시험을 다섯 번 보기: 교차검증

연습 시험을 한 번만 보면 운이 섞여요. 쉬운 문제만 나왔을 수도 있으니까요. 그래서 데이터를 다섯 묶음으로 나눠 **시험지를 바꿔 가며 다섯 번** 봅니다.

@@fig folds | 모든 승객이 한 번씩 연습 시험 문제가 돼요. 다섯 점수의 평균을 실력으로 봅니다.

```python run
from sklearn.model_selection import cross_val_score, StratifiedKFold

folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

models = {
    "Sex only": None,
    "Decision tree": DecisionTreeClassifier(max_depth=3, random_state=42),
    "Random forest": RandomForestClassifier(n_estimators=200, max_depth=5, random_state=42),
}
for name, model in models.items():
    if model is None:
        print(f"{name:15s} 평균 {(X['Sex'] == y).mean():.3f}")
    else:
        scores = cross_val_score(model, X, y, cv=folds)
        print(f"{name:15s} 평균 {scores.mean():.3f}  각 점수 {scores.round(3).tolist()}")
```

이번에는 랜덤 포레스트의 평균이 0.828로 가장 높아요. 한 번 볼 때와 순위가 바뀌었습니다. 하지만 각 점수가 0.80에서 0.86까지 흔들리는 데 비하면 트리와의 차이 0.006은 아주 작아요. **두 모델의 실력은 거의 비슷하고, 작은 점수 차이는 운일 수 있다**고 읽는 것이 정직한 해석입니다. 둘 다 기준 점수보다 낫다는 점은 분명하고요.

모델이 어떤 단서를 많이 썼는지도 확인해 봅시다.

```python run alt=단서별 중요도 막대그래프
importance = pd.Series(forest.feature_importances_, index=X.columns).sort_values()
fig, ax = plt.subplots(figsize=(8, 3.2))
bars = ax.barh(importance.index, importance.values, height=0.55, color="#257de0")
ax.bar_label(bars, fmt="%.2f", padding=3)
ax.set_xlim(0, importance.max() * 1.15)
ax.set_title("Feature importance")
ax.spines[["top", "right"]].set_visible(False)
plt.show()
```

`Sex`(성별)가 압도적이에요. 3단계에서 그래프로 찾은 단서와 모델의 판단이 일치합니다.

# 10. 캐글에 제출하기

연습 시험이 끝났으니, 숨겨 두었던 데이터까지 891명 전부로 다시 공부하고 진짜 시험지를 풉니다.

```python run
final_model = RandomForestClassifier(n_estimators=200, max_depth=5, random_state=42)
final_model.fit(X, y)

submission = pd.DataFrame({
    "PassengerId": test["PassengerId"],
    "Survived": final_model.predict(X_test),
})
submission.to_csv("submission.csv", index=False)

print("크기:", submission.shape)
submission.head()
```

`index=False`를 빼먹으면 맨 앞에 번호 열이 하나 더 생겨서 제출 오류가 나요. 열은 두 개, 행은 418개여야 합니다.

**제출 순서**

1. 캐글에 가입하고 [타이타닉 대회 페이지](https://www.kaggle.com/competitions/titanic)에서 대회에 참가합니다.
2. 제출 버튼(Submit Predictions)을 누르고 `submission.csv`를 올립니다.
3. 잠시 뒤 점수와 순위가 나와요.

:::warn 점수를 볼 때 알아 두세요
이런 기본 모델은 보통 0.77~0.79 정도가 나와요. 연습 시험 점수보다 조금 낮아도 이상한 일이 아닙니다. 순위표 맨 위의 1.0점은 대부분 공개된 실제 승객 명단을 보고 적은 답이라 비교할 필요가 없어요. 하루 제출 횟수에도 제한이 있으니 대회 페이지에서 확인하세요.
:::

# 11. 정리와 도전 과제

오늘 한 일을 한 문장씩 정리해 볼게요.

| 단계 | 한 일 | 핵심 코드 |
|---|---|---|
| 데이터 보기 | 크기와 앞부분 확인 | `shape`, `head()` |
| 단서 찾기 | 묶어서 생존율 비교 | `groupby()` |
| 다듬기 | 빈칸 채우고 숫자로 바꾸기 | `fillna()`, `map()` |
| 학습 | 트리와 숲 만들기 | `fit()` |
| 검증 | 숨겨 둔 문제로 확인 | `cross_val_score()` |
| 제출 | 답안 파일 만들기 | `to_csv()` |

:::try 도전 과제: 이름 속에 숨은 단서
`Name`에는 `Mr`, `Mrs`, `Master`(남자아이) 같은 호칭이 들어 있어요. 호칭별 생존율을 구해 보세요.

힌트: `train["Name"].str.extract(r" ([A-Za-z]+)\.")[0]`은 "빈칸 다음에 나오고 마침표로 끝나는 영어 단어"를 꺼내 줍니다.
---
```python answer
title = train["Name"].str.extract(r" ([A-Za-z]+)\.")[0]
print(train.groupby(title)["Survived"].agg(["mean", "count"]).query("count >= 10").round(2))
```
`Master`는 약 57%, `Mr`는 약 16%예요. 같은 남성이라도 어린이는 훨씬 많이 살아남았죠. 이 호칭을 숫자로 바꿔 `make_features`에 넣고 교차검증 점수가 오르는지 확인해 보세요. 이것이 바로 특성 공학입니다.
:::
