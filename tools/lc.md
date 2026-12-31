# 0. 오늘의 항로

사람은 삐뚤빼뚤한 글씨도 척 보면 읽어요. 그런데 "3은 어떤 모양인가?"를 규칙으로 적어 보라고 하면 막막합니다. 이렇게 **규칙을 말로 적기 어려운 문제**에서 딥러닝이 힘을 발휘해요.

오늘은 신경망을 **직접 만들어서** 손글씨 숫자를 읽게 합니다. 도구에 맡기기 전에 속을 한 번 들여다보면, 앞으로 어떤 딥러닝 모델을 만나도 겁나지 않을 거예요.

@@fig loop | 신경망은 예측하고, 틀린 정도를 재고, 조금 고치는 일을 수백 번 되풀이하며 배워요.

:::concept 딥러닝이란?
머신러닝의 한 갈래로, **층을 여러 개 쌓은 신경망**을 쓰는 방법이에요. 이미지, 소리, 글처럼 사람이 단서를 하나하나 정해 주기 어려운 자료에 강합니다.
:::

# 1. 컴퓨터는 그림을 숫자로 봐요

컴퓨터에게 그림은 숫자가 적힌 표입니다. 한 칸을 **픽셀**이라고 하고, 숫자는 얼마나 진한지를 나타내요.

@@fig pixel | 실제 손글씨 숫자 하나를 8×8 픽셀의 숫자로 나타낸 모습. 숫자가 클수록 진합니다.

캐글의 [Digit Recognizer](https://www.kaggle.com/competitions/digit-recognizer) 대회는 28×28 픽셀 그림을 써요. 여기서는 브라우저에서도 빠르게 배울 수 있는 8×8 그림으로 원리를 익히고, 마지막에 캐글용 코드로 넘어갑니다.

```python run
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits

digits = load_digits()
print("그림 묶음:", digits.images.shape)
print("한 줄로 편 것:", digits.data.shape)
print("첫 그림의 정답:", digits.target[0])
```

그림이 1797장이고, 8×8 = 64개의 픽셀이 곧 **단서 64개**예요.

```python run alt=손글씨 숫자 그림 열 장
fig, axes = plt.subplots(1, 10, figsize=(11, 1.6))
for i, ax in enumerate(axes):
    ax.imshow(digits.images[i], cmap="gray_r")
    ax.set_title(digits.target[i])
    ax.axis("off")
plt.show()
```

# 2. 데이터 준비하기

픽셀 값은 0부터 16까지예요. 16으로 나눠 **0과 1 사이로** 맞춥니다. 이것을 **정규화**라고 하고, 신경망이 안정적으로 배우게 도와줘요.

```python run
from sklearn.model_selection import train_test_split

X = digits.data / 16
y = digits.target
X_train, X_valid, y_train, y_valid = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
print(X_train.shape, X_valid.shape)
```

정답이 10종류니까, 아무렇게나 찍으면 10% 정도 맞아요. 단순한 모델의 점수도 재 둡시다.

```python run
from sklearn.linear_model import LogisticRegression

simple = LogisticRegression(max_iter=2000).fit(X_train, y_train)
print("로지스틱 회귀:", round(simple.score(X_valid, y_valid), 3))
```

:::warn 딥러닝이 항상 정답은 아니에요
작은 데이터에서는 단순한 모델도 이렇게 잘합니다. 기준 점수를 재지 않으면 복잡한 모델이 정말 도움이 되는지 알 수 없어요.
:::

:::concept 원-핫 인코딩
숫자 3을 `[0,0,0,1,0,0,0,0,0,0]`처럼 **자리로** 나타내는 방법이에요. 9가 3보다 "세 배 큰 정답"이 아니라 그냥 다른 종류라는 것을 알려 줍니다.
:::

```python run
Y_train = np.eye(10)[y_train]   # 원-핫으로 바꾸기
print("정답", y_train[0], "→", Y_train[0].astype(int))
```

# 3. 뉴런 하나

뉴런은 간단한 계산기예요. 입력마다 **가중치(중요한 정도)**를 곱해 더하고, **편향**을 더한 뒤, 활성화 함수를 통과시킵니다.

@@fig neuron | 입력 × 가중치를 모두 더하고 편향을 더한 다음, 음수면 0으로 만들어요.

```python run
# 추가 예제: "소풍 갈까?"를 정하는 뉴런
x = np.array([1.0, 0.0, 1.0])     # 날씨 좋음(1), 숙제 다 했나(0), 친구도 가나(1)
w = np.array([0.6, 0.3, 0.5])     # 내가 중요하게 여기는 정도
b = -0.8                          # 웬만하면 집에 있고 싶은 마음
z = (x * w).sum() + b
print("점수:", round(z, 2), "→ ReLU 통과:", round(max(0, z), 2))
```

`(x * w).sum()`은 `x @ w`로도 쓸 수 있어요. `@`는 짝끼리 곱해서 모두 더하라는 기호입니다.

:::concept 활성화 함수와 ReLU
**ReLU(렐루)**는 음수면 0, 양수면 그대로 내보내는 함수예요. 직선 계산만 쌓으면 아무리 여러 층이어도 결국 직선 하나와 같아요. 중간에 이렇게 **꺾어 주어야** 복잡한 모양을 배울 수 있습니다.
:::

# 4. 뉴런을 모아 신경망으로

뉴런 32개를 나란히 놓아 한 층을 만들고, 그 결과를 숫자 0~9를 맡은 뉴런 10개로 보냅니다.

@@fig network | 픽셀 64개 → 은닉층 32개 → 출력 10개. 선 하나하나가 배워야 할 가중치예요.

```python run
rng = np.random.default_rng(42)
W1 = rng.normal(0, 0.1, (64, 32))   # 입력 64 → 은닉 32
b1 = np.zeros(32)
W2 = rng.normal(0, 0.1, (32, 10))   # 은닉 32 → 출력 10
b2 = np.zeros(10)
print("배워야 할 숫자:", W1.size + b1.size + W2.size + b2.size, "개")
```

처음에는 가중치를 **무작위 작은 값**으로 둬요. 아직 아무것도 모르는 상태입니다.

출력 10개는 그냥 점수라서 해석하기 어려워요. **소프트맥스**로 모두 더하면 1이 되는 확률로 바꿉니다.

```python run
def softmax(z):
    e = np.exp(z - z.max(axis=1, keepdims=True))   # 큰 수로 넘치지 않게 최댓값을 빼 줌
    return e / e.sum(axis=1, keepdims=True)

# 추가 예제: 점수를 확률로
print(softmax(np.array([[2.0, 1.0, 0.1]])).round(2))
```

입력에서 출력까지 계산하는 과정을 **순전파**라고 해요.

```python run
def forward(X):
    h = np.maximum(0, X @ W1 + b1)   # 은닉층: 곱해서 더하고 ReLU
    p = softmax(h @ W2 + b2)         # 출력층: 확률 10개
    return h, p

_, p = forward(X_valid)
print("배우기 전 정확도:", round((p.argmax(axis=1) == y_valid).mean(), 3))
```

배우기 전이라 찍는 것보다도 못하네요. 이제 가르쳐 봅시다.

# 5. 얼마나 틀렸나: 손실

정답에 준 확률이 높으면 칭찬, 낮으면 벌점을 줍니다. 이 벌점을 **손실(loss)**이라고 해요. 분류에서는 보통 **교차 엔트로피**를 씁니다.

```python run
# 추가 예제: 정답에 준 확률에 따른 벌점
for prob in [0.9, 0.5, 0.1, 0.01]:
    print("정답 확률", prob, "→ 벌점", round(-np.log(prob), 2))
```

확신을 가지고 틀리면(정답에 1%만 주면) 벌점이 아주 커져요.

# 6. 조금씩 고치기: 경사 하강법

안개 낀 산에서 가장 낮은 곳을 찾는다고 생각해 보세요. 멀리 보이지 않아도 발밑의 **기울기**는 느낄 수 있죠. 내리막 쪽으로 한 걸음씩 가면 됩니다.

@@fig descent | 기울기의 반대 방향으로 한 걸음씩. 걸음의 크기가 학습률이에요.

```python run
# 추가 예제: (w - 3)²이 가장 작아지는 w 찾기
w = 0.0
for step in range(1, 9):
    grad = 2 * (w - 3)      # 지금 자리의 기울기
    w = w - 0.3 * grad      # 반대 방향으로 한 걸음 (학습률 0.3)
    print(step, round(w, 3))
```

w가 정답인 3에 점점 가까워집니다.

:::try 직접 해보기
학습률 0.3을 `0.01`과 `1.1`로 바꾸면 어떻게 될까요? 짐작한 다음 실행해 보세요.
---
```python answer
for lr in [0.01, 1.1]:
    w = 0.0
    for step in range(8):
        w = w - lr * 2 * (w - 3)
    print("학습률", lr, "→", round(w, 2))
```
0.01은 너무 느려서 8걸음으로는 어림없고, 1.1은 너무 커서 골짜기를 건너뛰며 점점 **멀어져요.** 학습률은 딥러닝에서 가장 중요한 설정 가운데 하나입니다.
:::

# 7. 신경망 학습시키기

신경망에는 고칠 숫자가 2410개 있어요. 각각의 기울기는 출력에서 입력 쪽으로 **거꾸로 계산하며** 구합니다. 이것이 **역전파**예요.

```python run
lr = 0.5
history = []
for epoch in range(301):
    # 1. 예측하기
    h, p = forward(X_train)
    # 2. 틀린 정도 재기
    loss = -np.log(p[range(len(y_train)), y_train]).mean()
    # 3. 거꾸로 기울기 구하기 (역전파)
    g = (p - Y_train) / len(X_train)
    gh = (g @ W2.T) * (h > 0)
    # 4. 조금 고치기
    W2 -= lr * (h.T @ g)
    b2 -= lr * g.sum(axis=0)
    W1 -= lr * (X_train.T @ gh)
    b1 -= lr * gh.sum(axis=0)

    acc = (forward(X_valid)[1].argmax(axis=1) == y_valid).mean()
    history.append((loss, acc))
    if epoch % 50 == 0:
        print(f"{epoch:3d}번째  손실 {loss:.3f}  정확도 {acc:.3f}")
```

:::warn 이 칸은 다시 실행하면 이어서 배워요
가중치가 이미 바뀐 상태라 처음과 결과가 다릅니다. 처음부터 다시 하려면 4장의 가중치 만드는 칸부터 실행하세요.
:::

`g = p - Y`가 핵심이에요. **예측 확률과 정답의 차이**가 그대로 고칠 신호가 됩니다. 식을 다 이해하지 못해도 괜찮아요. "예측 → 손실 → 기울기 → 고치기" 네 단계만 기억하세요.

:::concept 에폭(epoch)
전체 자료를 한 바퀴 다 공부하면 1에폭이에요. 문제집을 300번 푼 셈입니다. 자료가 많을 때는 조금씩 나눠 공부하는데, 그 한 묶음을 **미니배치**라고 해요.
:::

```python run alt=학습이 진행되며 손실은 줄고 정확도는 오르는 그래프
loss_h, acc_h = zip(*history)
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
axes[0].plot(loss_h, color="#f47230", lw=2)
axes[0].set_title("Loss (lower is better)")
axes[1].plot(acc_h, color="#257de0", lw=2)
axes[1].set_title("Validation accuracy")
for ax in axes:
    ax.set_xlabel("Epoch")
    ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
```

# 8. 틀린 문제 살펴보기

점수만 보고 끝내지 마세요. **무엇을 틀렸는지** 보면 다음에 할 일이 보입니다.

```python run alt=신경망이 틀린 손글씨 그림들
pred = forward(X_valid)[1].argmax(axis=1)
wrong = np.where(pred != y_valid)[0]
print("틀린 그림:", len(wrong), "장 /", len(y_valid), "장")

fig, axes = plt.subplots(1, 8, figsize=(11, 2))
for ax in axes:
    ax.axis("off")
for i, ax in zip(wrong, axes):
    ax.imshow(X_valid[i].reshape(8, 8), cmap="gray_r")
    ax.set_title(f"true {y_valid[i]} / pred {pred[i]}", fontsize=9)
plt.show()
```

사람이 봐도 헷갈리는 그림이 섞여 있죠?

:::concept 혼동 행렬
"실제로는 8인데 1로 읽었다"처럼 **무엇을 무엇으로 착각했는지** 센 표예요. 대각선은 맞힌 개수, 나머지는 실수입니다.
:::

```python run
import pandas as pd
from sklearn.metrics import confusion_matrix

pd.DataFrame(confusion_matrix(y_valid, pred),
             index=[f"실제 {i}" for i in range(10)], columns=[f"예측 {i}" for i in range(10)])
```

# 9. 외우지 않게 하기

신경망은 힘이 센 만큼 **과적합**도 잘해요. 자주 쓰는 방법 세 가지를 알아 두세요.

| 방법 | 하는 일 | 비유 |
|---|---|---|
| 조기 종료 | 검증 점수가 더 좋아지지 않으면 멈추기 | 컨디션이 떨어지기 전에 공부 끝내기 |
| 드롭아웃 | 배울 때 뉴런 일부를 무작위로 쉬게 하기 | 한 친구에게만 의지하지 않는 모둠 활동 |
| 데이터 증강 | 그림을 조금 돌리거나 옮겨 자료 늘리기 | 숫자만 바꾼 응용문제 풀기 |

실제로는 우리가 만든 과정을 도구가 대신해 줍니다. scikit-learn에서는 몇 줄이면 돼요.

```python run
from sklearn.neural_network import MLPClassifier

net = MLPClassifier(hidden_layer_sizes=(64,), early_stopping=True,
                    max_iter=500, n_iter_no_change=20, random_state=42)
net.fit(X_train, y_train)
print("정확도:", round(net.score(X_valid, y_valid), 3), "/ 공부한 에폭:", net.n_iter_)
```

# 10. 그림 전문가, 합성곱 신경망

지금까지는 그림을 한 줄로 펴서 넣었어요. 그러면 **위아래로 이웃한 픽셀**이라는 정보가 사라집니다. **합성곱 신경망(CNN)**은 작은 창을 그림 위로 옮겨 가며 선이나 모서리 같은 무늬를 찾아요.

@@fig cnn | 같은 창(필터)을 그림 전체에 옮겨 쓰기 때문에, 무늬가 어디에 있든 찾아냅니다.

```python run
# 추가 예제: 세로줄을 찾는 3×3 필터
img = np.array([[0, 0, 1, 1, 0],
                [0, 0, 1, 1, 0],
                [0, 0, 1, 1, 0],
                [0, 0, 1, 1, 0]])
kernel = np.array([[-1, 0, 1],
                   [-1, 0, 1],
                   [-1, 0, 1]])
out = [[(img[r:r+3, c:c+3] * kernel).sum() for c in range(3)] for r in range(2)]
print(np.array(out))
```

왼쪽이 비고 오른쪽이 칠해진 곳(세로 경계)에서는 3, 반대로 칠해진 곳에서 비는 경계에서는 -3이 나와요. CNN은 이런 필터의 숫자를 사람이 정하지 않고 **스스로 배웁니다.**

## 캐글에서 PyTorch로 도전하기

딥러닝에서는 PyTorch 같은 전문 도구를 써요. 이 부분은 브라우저에서 실행되지 않으니 **캐글 노트북**에서 실행하세요. Digit Recognizer 데이터를 추가하고, 설정에서 GPU를 켜면 더 빠릅니다. 아래 결과는 원본 MNIST 자료를 대회와 같은 모양으로 만들어 실행한 것이라, 여러분의 숫자는 조금 다를 수 있어요.

```python kaggle
import torch
from torch import nn
from pathlib import Path

torch.manual_seed(42)
device = "cuda" if torch.cuda.is_available() else "cpu"

def find_file(folder, name):
    for base in ["/kaggle/input", "data", "../data"]:
        if Path(base).exists():
            for p in sorted(Path(base).rglob(name)):
                if folder in str(p):
                    return p
    raise FileNotFoundError(f"data/{folder} 폴더에 {name} 파일을 넣어 주세요.")

train = pd.read_csv(find_file("digit-recognizer", "train.csv"))
test = pd.read_csv(find_file("digit-recognizer", "test.csv"))

def to_tensor(df):
    return torch.tensor(df.values, dtype=torch.float32).reshape(-1, 1, 28, 28) / 255

images = to_tensor(train.drop(columns="label")).to(device)
labels = torch.tensor(train["label"].values).to(device)
order = torch.randperm(len(images), device=device)
valid_i, train_i = order[:4000], order[4000:]   # 4000장은 연습 시험용
print(images.shape, len(train_i), len(valid_i))
```

```python kaggle
model = nn.Sequential(
    nn.Conv2d(1, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),    # 28 → 14
    nn.Conv2d(16, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),   # 14 → 7
    nn.Flatten(), nn.Dropout(0.3),
    nn.Linear(32 * 7 * 7, 10),
).to(device)
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
loss_fn = nn.CrossEntropyLoss()   # 소프트맥스와 손실 계산을 함께 해 줌

for epoch in range(5):
    model.train()
    for idx in train_i[torch.randperm(len(train_i), device=device)].split(128):   # 미니배치
        loss = loss_fn(model(images[idx]), labels[idx])   # 1·2. 예측하고 손실 재기
        optimizer.zero_grad()
        loss.backward()                                   # 3. 역전파
        optimizer.step()                                  # 4. 고치기
    model.eval()
    with torch.no_grad():
        acc = (model(images[valid_i]).argmax(1) == labels[valid_i]).float().mean().item()
    print(f"{epoch + 1}에폭  검증 정확도 {acc:.4f}")
```

주석을 보세요. 7장에서 손으로 만든 **네 단계와 똑같습니다.** `loss.backward()` 한 줄이 역전파를 대신해 줄 뿐이에요.

```python kaggle
model.eval()
with torch.no_grad():
    answer = torch.cat([model(part).argmax(1).cpu() for part in to_tensor(test).to(device).split(1000)])

submission = pd.DataFrame({"ImageId": range(1, len(answer) + 1), "Label": answer.numpy()})
submission.to_csv("submission.csv", index=False)
print(submission.shape)
```

# 11. 정리와 도전 과제

| 단계 | 하는 일 | 우리 코드 | PyTorch |
|---|---|---|---|
| 순전파 | 예측하기 | `forward(X)` | `model(x)` |
| 손실 | 틀린 정도 재기 | `-np.log(p)` | `loss_fn` |
| 역전파 | 기울기 구하기 | `g`, `gh` | `loss.backward()` |
| 갱신 | 조금 고치기 | `W -= lr * ...` | `optimizer.step()` |

:::try 도전 과제: 은닉층 크기 바꾸기
`MLPClassifier`의 은닉층을 4, 16, 64, 256개로 바꾸면 정확도가 어떻게 달라질까요?
---
```python answer
for size in [4, 16, 64, 256]:
    m = MLPClassifier(hidden_layer_sizes=(size,), max_iter=2000, random_state=42).fit(X_train, y_train)
    print(size, "공부한 문제:", round(m.score(X_train, y_train), 3), " 처음 보는 문제:", round(m.score(X_valid, y_valid), 3))
```
4개는 너무 적어 덜 배웁니다(과소적합). 크기를 늘리면 좋아지다가 어느 순간부터는 거의 그대로예요. 크다고 끝없이 좋아지지는 않습니다.
:::
