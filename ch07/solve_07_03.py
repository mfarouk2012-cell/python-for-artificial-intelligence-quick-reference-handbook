from desk import TRAIN, encode
groups = TRAIN.copy()
groups[0] = "camera cameras"
print(encode("camera", groups))
