# 0. 오늘의 항로

미국 아이오와주 에임스의 집 1460채에는 넓이, 지은 해, 품질 같은 정보와 **팔린 가격**이 적혀 있어요. 오늘의 질문은 이것입니다. **"집의 정보만 보고 얼마에 팔릴지 맞힐 수 있을까?"**

A편에서는 생존과 사망 중 하나를 골랐죠. 이번에는 **숫자의 크기**를 맞혀야 해요. 이런 문제를 **회귀(regression)**라고 합니다.

@@fig regflow | 큰 흐름은 A편과 같아요. 정답이 숫자로 바뀌면서 오차를 재는 법이 새로 필요합니다.

# 1. 문제와 채점 방식 이해하기

| 파일 | 들어 있는 것 |
|---|---|
| `train.csv` | 집 1460채의 정보 + **가격** `SalePrice` |
| `test.csv` | 집 1459채의 정보 (가격 없음) |
| `data_description.txt` | 열 79개의 뜻 |

분류에서는 "맞았다, 틀렸다"를 셌지만, 가격은 1원도 틀리지 않고 맞힐 수 없어요. 그래서 **얼마나 빗나갔는지**를 잽니다.

@@fig error | 점은 실제 가격, 직선은 예측이에요. 세로 점선의 길이가 오차입니다.

:::concept MAE와 RMSE
- **MAE**(평균 절대 오차): 오차의 크기를 그냥 평균 낸 값
- **RMSE**(평균 제곱근 오차): 오차를 **제곱해서** 평균 낸 뒤 제곱근을 씌운 값

제곱하면 큰 실수가 훨씬 크게 반영돼요. 그래서 RMSE는 "크게 틀리는 것"을 싫어하는 점수입니다.
:::

```python run
import numpy as np

# 추가 예제: 두 사람이 집 네 채의 가격을 예측했어요 (단위: 억 원)
real = np.array([3, 4, 5, 6])
kim = np.array([4, 5, 4, 5])    # 매번 1억씩 틀림
lee = np.array([3, 4, 5, 10])   # 세 번은 정확, 한 번은 4억 틀림

for name, pred in [("김", kim), ("이", lee)]:
    mae = np.abs(pred - real).mean()
    rmse = np.sqrt(((pred - real) ** 2).mean())
    print(name, "MAE:", mae, "RMSE:", rmse)
```

MAE로는 비긴 두 사람이 RMSE로는 달라요. 한 번 크게 틀린 이 씨의 RMSE가 두 배입니다.

# 2. 데이터 불러오기

```python run
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

def find_file(folder, name):
    """캐글 폴더와 내 컴퓨터의 data 폴더에서 파일을 찾아 줍니다."""
    for base in ["/kaggle/input", "data", "../data"]:
        if Path(base).exists():
            for p in sorted(Path(base).rglob(name)):
                if folder in str(p):
                    return p
    raise FileNotFoundError(f"data/{folder} 폴더에 {name} 파일을 넣어 주세요.")

train = pd.read_csv(find_file("house-prices", "train.csv"))
test = pd.read_csv(find_file("house-prices", "test.csv"))
print(train.shape, test.shape)
```

열이 81개나 돼요! 처음부터 다 쓰려고 하면 길을 잃기 쉽습니다. **이해할 수 있는 몇 개**로 시작해서 늘려 가는 것이 좋은 전략이에요.

```python run
train.isna().sum().sort_values(ascending=False).head(6)
```

`PoolQC`(수영장 품질)는 1460채 중 1453채가 비어 있네요. 조사를 빠뜨린 걸까요? 설명서를 보면 여기서 빈칸은 **"수영장이 없음"**이라는 뜻이에요.

:::warn 빈칸의 뜻부터 확인하세요
"모른다"와 "없다"는 다릅니다. 숫자를 채우기 전에 데이터 설명서를 먼저 읽으세요. 캐글에서는 Data 탭에 있어요.
:::

# 3. 정답 들여다보기

회귀 문제에서는 정답의 모양부터 봅니다.

```python run alt=집값 분포와 로그를 취한 집값 분포
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
axes[0].hist(train["SalePrice"] / 1000, bins=40, color="#257de0", edgecolor="white")
axes[0].set_title("Sale price (thousand dollars)")
axes[1].hist(np.log(train["SalePrice"]), bins=40, color="#257de0", edgecolor="white")
axes[1].set_title("log(sale price)")
for ax in axes:
    ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
print("평균:", round(train["SalePrice"].mean()), "/ 중앙값:", round(train["SalePrice"].median()))
```

**그래프 읽기:** 왼쪽 그래프는 오른쪽 꼬리가 길어요. 아주 비싼 집 몇 채가 평균을 끌어올려 평균이 중앙값보다 큽니다. 오른쪽처럼 **로그**를 씌우면 좌우가 고른 종 모양에 가까워져요. 로그는 8장에서 다시 만납니다.

# 4. 단서 찾기

집값과 함께 움직이는 숫자를 상관계수로 골라 봅시다.

```python run
corr = train.corr(numeric_only=True)["SalePrice"].sort_values(ascending=False)
corr.head(8).round(2)
```

| 열 | 뜻 |
|---|---|
| `OverallQual` | 전체 품질 (1~10) |
| `GrLivArea` | 지상 생활 면적 (제곱피트) |
| `GarageCars` | 차고에 들어가는 차 수 |
| `TotalBsmtSF` | 지하 면적 |

`GarageCars`와 `GarageArea`는 사실상 같은 이야기예요. 차가 많이 들어가면 차고도 넓으니까요. 비슷한 단서는 하나만 있어도 됩니다.

```python run alt=생활 면적과 집값 산점도, 큰 집 두 채가 싸게 팔린 모습
fig, ax = plt.subplots(figsize=(8, 4.4))
odd = (train["GrLivArea"] > 4000) & (train["SalePrice"] < 300000)
ax.scatter(train.loc[~odd, "GrLivArea"], train.loc[~odd, "SalePrice"] / 1000, s=20, color="#257de0", alpha=0.5, label="Houses")
ax.scatter(train.loc[odd, "GrLivArea"], train.loc[odd, "SalePrice"] / 1000, s=80, color="#f47230", marker="D", label="Large but cheap")
ax.set_xlabel("Living area (sq ft)")
ax.set_ylabel("Sale price (thousand dollars)")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False)
plt.show()
```

**그래프 읽기:** 넓을수록 비싸지는 흐름이 뚜렷해요. 그런데 주황색 두 채는 아주 넓은데도 쌉니다. 이런 점은 직선을 자기 쪽으로 끌어당기기 때문에 기억해 두어야 해요.

# 5. 기준 점수 만들기

```python run
from sklearn.model_selection import train_test_split

features = ["OverallQual", "GrLivArea", "GarageCars", "TotalBsmtSF", "YearBuilt", "FullBath"]
X = train[features]
y = train["SalePrice"]
X_train, X_valid, y_train, y_valid = train_test_split(X, y, test_size=0.2, random_state=42)

def kaggle_score(pred, real):
    """캐글과 같은 방식: 로그를 씌운 값끼리의 RMSE (작을수록 좋아요)"""
    pred = np.clip(pred, 1, None)   # 로그는 0 이하를 계산할 수 없어서 최소 1로
    return np.sqrt(((np.log(pred) - np.log(real)) ** 2).mean())

baseline = np.full(len(y_valid), y_train.median())   # 모두 중앙값이라고 답하기
print("평균 오차(달러):", round(np.abs(baseline - y_valid).mean()))
print("캐글 점수:", round(kaggle_score(baseline, y_valid), 3))
```

:::warn 이 점수는 작을수록 좋아요
정확도와 반대입니다. 캐글에서는 문제마다 채점 방식이 다르니, **무엇으로 채점하고 어느 쪽이 좋은지**를 가장 먼저 확인하세요.
:::

이 대회가 로그를 쓰는 이유는 **비율**로 비교하기 위해서예요. 10만 달러 집을 1만 달러 틀린 것과 100만 달러 집을 10만 달러 틀린 것을 똑같이 "10% 틀렸다"고 봅니다.

# 6. 직선 하나로 예측하기: 선형 회귀

가장 단순한 예측은 직선이에요. 중학교에서 배운 일차함수 `y = ax + b` 그대로입니다.

```python run
from sklearn.linear_model import LinearRegression

line = LinearRegression()
line.fit(X_train[["GrLivArea"]], y_train)
print("기울기 a:", round(line.coef_[0], 1))
print("절편 b:", round(line.intercept_))

pred = line.predict(X_valid[["GrLivArea"]])
print("평균 오차(달러):", round(np.abs(pred - y_valid).mean()))
print("캐글 점수:", round(kaggle_score(pred, y_valid), 3))
```

기울기의 뜻은 **"1제곱피트 넓어질 때마다 약 102달러 비싸진다"**예요. 모델이 배운 것을 말로 설명할 수 있다는 점이 선형 회귀의 큰 장점입니다.

:::concept 직선은 어떻게 정해질까: 최소제곱법
직선을 이리저리 움직이면서 **오차의 제곱을 모두 더한 값이 가장 작아지는** 직선을 고릅니다.
:::

```python run
# 추가 예제: 기울기를 바꿔 가며 오차가 가장 작은 직선 찾기
hours = np.array([1, 2, 3, 4])
score = np.array([12, 19, 31, 38])
for a in [8, 9, 10, 11]:
    print("기울기", a, "→ 오차 제곱의 합", ((a * hours - score) ** 2).sum())
```

기울기 10일 때가 가장 작죠? 컴퓨터는 이 일을 계산으로 한 번에 해냅니다.

# 7. 단서를 여러 개 쓰기

단서가 여섯 개면 식도 길어져요. `가격 = a1×품질 + a2×면적 + ... + b`

```python run
multi = LinearRegression().fit(X_train, y_train)
pred = multi.predict(X_valid)
print("평균 오차(달러):", round(np.abs(pred - y_valid).mean()))
print("캐글 점수:", round(kaggle_score(pred, y_valid), 3))
print("가장 싼 예측:", round(pred.min()), "달러 / 실제 최저가:", y_valid.min(), "달러")
```

평균 오차는 확 줄었어요. 그런데 **캐글 점수는 별로 좋아지지 않았습니다.** 가장 싼 예측을 보세요. 집 한 채가 3천 달러 정도라니 말이 안 되죠. 직선은 싼 집 쪽에서 0이나 음수까지 내려갈 수 있어서, 비율로 채점하면 큰 벌점을 받아요.

# 8. 로그로 문제 바꾸기

해결책은 정답에 **로그**를 씌워서 배우고, 예측한 뒤에 되돌리는 거예요.

@@fig log | 원래 눈금에서는 뒤로 갈수록 간격이 벌어지지만, 로그 눈금에서는 두 배가 언제나 같은 간격이에요.

:::concept 로그와 지수
로그는 "몇 번 곱해야 이 수가 되나?"를 묻는 계산이에요. 10을 3번 곱하면 1000이니, 밑이 10인 로그 1000은 3입니다. `np.log`는 밑으로 약 2.718을 쓰고, `np.exp`가 되돌리는 계산입니다.
:::

```python run
# 추가 예제: 로그는 비율을 차이로 바꿔 줍니다
print(round(np.log(200) - np.log(100), 3))
print(round(np.log(2000) - np.log(1000), 3))
print(round(np.exp(np.log(500))))   # 되돌리기
```

100이 200이 되는 것도, 1000이 2000이 되는 것도 "두 배"니까 로그 차이가 같아요.

```python run
log_model = LinearRegression().fit(X_train, np.log(y_train))   # 로그 가격을 배우기
pred = np.exp(log_model.predict(X_valid))                      # 달러로 되돌리기
print("평균 오차(달러):", round(np.abs(pred - y_valid).mean()))
print("캐글 점수:", round(kaggle_score(pred, y_valid), 3))
```

**0.268에서 0.174로** 크게 좋아졌어요. 모델도 단서도 그대로인데 정답의 모양만 바꾼 결과입니다. `np.exp`의 결과는 항상 0보다 커서 이상한 가격도 나오지 않아요.

# 9. 더 강한 모델: 부스팅

A편의 랜덤 포레스트는 여러 트리가 **동시에** 의견을 냈어요. **그래디언트 부스팅**은 트리가 **차례로** 나와서 앞 트리가 틀린 만큼을 고칩니다.

@@fig boost | 앞 트리가 남긴 오차를 다음 트리가 배웁니다. 조금씩 정답에 가까워져요.

```python run
# 추가 예제: 부스팅의 원리를 숫자로 따라가기
target = 100
guess = 60                       # 첫 짐작
for step in range(1, 6):
    error = target - guess       # 남은 오차
    guess = guess + 0.5 * error  # 오차의 절반만큼만 고치기
    print(step, "번째:", guess)
```

한 번에 다 고치지 않고 **조금씩** 고치는 이유는 과적합을 막기 위해서예요. 고치는 비율을 **학습률(learning rate)**이라고 합니다.

이제 세 모델을 교차검증으로 공정하게 비교합시다.

```python run
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import KFold, cross_val_score

folds = KFold(n_splits=5, shuffle=True, random_state=42)
models = {
    "Linear": LinearRegression(),
    "Random forest": RandomForestRegressor(n_estimators=100, random_state=42),
    "Boosting": GradientBoostingRegressor(random_state=42),
}
results = {}
for name, model in models.items():
    s = -cross_val_score(model, X, np.log(y), cv=folds, scoring="neg_root_mean_squared_error")
    results[name] = s
    print(f"{name:14s} 평균 {s.mean():.3f}  각 점수 {s.round(3).tolist()}")
```

scikit-learn은 "클수록 좋다"로 통일하려고 오차에 마이너스를 붙여서 돌려줘요. 그래서 앞에 `-`를 붙여 되돌렸습니다.

두 트리 모델의 평균이 선형 회귀보다 조금 좋아요. 세 번째 묶음에서는 모두 점수가 나쁜데, 특히 선형 회귀가 많이 흔들렸습니다. 4장에서 본 **넓은데 싼 집**의 영향인지 도전 과제에서 확인해 보세요.

:::concept 파이프라인: 준비 과정까지 한 묶음으로
빈칸 채우기 같은 준비도 train에서만 배워야 해요. `make_pipeline`으로 "채우기 → 모델"을 묶으면, 교차검증을 할 때 묶음마다 알아서 새로 배우기 때문에 데이터 누수를 막아 줍니다.
:::

# 10. 제출 파일 만들기

```python run
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer

print("test의 빈칸:", test[features].isna().sum().sum())
final = make_pipeline(SimpleImputer(strategy="median"), GradientBoostingRegressor(random_state=42))
final.fit(X, np.log(y))

submission = pd.DataFrame({"Id": test["Id"], "SalePrice": np.exp(final.predict(test[features]))})
submission.to_csv("submission.csv", index=False)
print(submission.shape)
submission.head()
```

`np.exp`로 되돌리는 것을 잊으면 집값이 12달러쯤으로 나와요. 제출 전에 **숫자의 크기가 그럴듯한지** 꼭 눈으로 확인하세요.

[집값 대회 페이지](https://www.kaggle.com/competitions/house-prices-advanced-regression-techniques)에서 `submission.csv`를 올리면 점수가 나옵니다.

# 11. 정리와 도전 과제

| 배운 것 | 한 문장 |
|---|---|
| 회귀 | 숫자의 크기를 맞히는 문제 |
| RMSE | 큰 실수를 더 크게 벌주는 점수 |
| 선형 회귀 | 설명하기 쉬운 직선 모델 |
| 로그 변환 | 비율로 채점할 때 정답의 모양 바꾸기 |
| 부스팅 | 앞의 오차를 다음 트리가 고치기 |

:::try 도전 과제 1: 이상한 두 채를 빼면?
`GrLivArea`가 4000보다 넓은데 30만 달러보다 싼 집 두 채를 빼고 선형 회귀를 다시 교차검증해 보세요.
---
```python answer
keep = ~((train["GrLivArea"] > 4000) & (train["SalePrice"] < 300000))
s = -cross_val_score(LinearRegression(), X[keep], np.log(y[keep]), cv=folds, scoring="neg_root_mean_squared_error")
print(round(s.mean(), 3), s.round(3).tolist())
```
두 채만 뺐는데 평균 오차가 0.178에서 0.156으로 줄어요. 다만 검증 묶음에서도 어려운 집이 빠졌으니 점수가 좋아 보이는 면도 있습니다. 새 데이터에 그런 집이 또 있다면 여전히 크게 틀릴 거예요.
:::

:::try 도전 과제 2: 새 단서 만들기
지상 면적과 지하 면적을 더한 `TotalSF`를 만들어 부스팅 점수가 좋아지는지 확인해 보세요.
---
```python answer
X2 = X.copy()
X2["TotalSF"] = X2["GrLivArea"] + X2["TotalBsmtSF"]
s = -cross_val_score(GradientBoostingRegressor(random_state=42), X2, np.log(y), cv=folds, scoring="neg_root_mean_squared_error")
print(round(s.mean(), 3), s.round(3).tolist())
```
바꾸기 전 점수와 비교해 보고, 차이가 묶음마다 흔들리는 폭보다 큰지 따져 보세요. 작은 차이라면 "좋아졌다"고 단정하기 어렵습니다.
:::
