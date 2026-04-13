from tensorflow.keras.models import load_model
model = load_model("../models/efficientnetb0_plantvillage_teacher.h5", compile=False)
model.save("../models/efficientnetb0_plantvillage_teacher_v2.h5")
