# 교재를 고치는 방법

`docs/`와 `notebooks/`는 여기 있는 원고에서 자동으로 만들어집니다. 직접 고치지 말고 원고를 고친 뒤 다시 만드세요.

| 파일 | 내용 |
|---|---|
| `l0.md`, `la.md`, `lb.md`, `lc.md` | 준비편, A편, B편, C편 원고 |
| `quiz.py` | 퀴즈 문제, 인정 답안, 채점 기준, 용어집 |
| `figs.py`, `demos.py` | 개념 그림, 수업 첫머리의 체험 |
| `style.css`, `assets/` | 디자인, 브라우저 실습과 채점 기능 |

다시 만들기 (저장소 맨 위 폴더에서):

```
pip install pandas matplotlib scikit-learn torch nbformat nbclient ipykernel markdown pygments pillow
python tools/build.py
```

`data/README.md`에 적힌 데이터가 모두 있어야 합니다.
