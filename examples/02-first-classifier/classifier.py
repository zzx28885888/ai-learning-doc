from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

X, y = load_iris(return_X_y=True)

print("| test_size | 训练样本 | 测试样本 | 准确率 |")
print("| --- | --- | --- | --- |")
for test_size in [0.2, 0.5, 0.8]:
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, stratify=y
    )
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)
    acc = accuracy_score(y_test, model.predict(X_test))
    print(f"| {test_size:.1f} | {len(X_train)} | {len(X_test)} | {acc:.3f} |")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
model = LogisticRegression(max_iter=1000).fit(X_train, y_train)
print("\n完整报告：")
print(classification_report(y_test, model.predict(X_test), target_names=load_iris().target_names))
