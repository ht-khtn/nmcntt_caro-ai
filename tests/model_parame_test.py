
import os
from pathlib import Path

from ai.Model import linear_caro
from ai.Dataset import dataset


# Xác định thư mục project
BASE_DIR = Path(__file__).resolve().parents[1]
AI_DIR = BASE_DIR / "ai"

DATA_PATH = AI_DIR / "dataset.json"
MODEL_PATH = AI_DIR / "model.json"


# Lưu lại model.json ban đầu để tránh ghi đè model thật
original_model = MODEL_PATH.read_bytes() if MODEL_PATH.exists() else None

# Lưu thư mục làm việc ban đầu
original_dir = Path.cwd()

try:
    # Chuyển working directory sang thư mục ai
    # Vì Model.py đang dùng đường dẫn tương đối "model.json"
    os.chdir(AI_DIR)

    # 1. Load dataset
    my_dataset = dataset(str(DATA_PATH))
    data = my_dataset.get_data()

    print("========== DATASET ==========")
    print("SO LUONG DATA:", len(data))

    if len(data) == 0:
        print("Dataset dang rong, khong the training.")

    else:
        # 2. Khởi tạo model
        model = linear_caro()

        print("\n========== BEFORE TRAINING ==========")
        print("WEIGHT BEFORE:", model.weight)
        print("BIAS BEFORE:", model.bias)

        loss_before = model.loss_calculate(data)
        print("LOSS BEFORE:", loss_before)

        # 3. Training
        model.comb(data)

        print("\n========== AFTER TRAINING ==========")
        print("WEIGHT AFTER:", model.weight)
        print("BIAS AFTER:", model.bias)

        loss_after = model.loss_calculate(data)
        print("LOSS AFTER:", loss_after)

        # 4. Kiểm tra dự đoán
        print("\n========== PREDICTIONS ==========")

        for index, (features, target) in enumerate(data[:1000]):
            prediction = model.predict(features)

            print(
                f"Sample {index + 1}: "
                f"Target = {target} | "
                f"Predict = {prediction}"
            )

finally:
    
    # Trở về thư mục làm việc ban đầu
    os.chdir(original_dir)

    print("\nDa khoi phuc model.json ban dau.")
