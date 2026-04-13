# backend/train_student.py
import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Conv2D, MaxPooling2D, Flatten, Dense, Dropout, GlobalAveragePooling2D
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.utils.class_weight import compute_class_weight
from tensorflow.keras.applications import EfficientNetB0

# ------------------------
# Paths & Hyperparameters
# ------------------------
BASE_DIR = os.path.abspath(".")
MODEL_DIR = os.path.join(BASE_DIR, "models")
os.makedirs(MODEL_DIR, exist_ok=True)

IMG_STUDENT = 150
IMG_TEACHER = 224
BATCH_SIZE = 32
EPOCHS = 10  # Increased from 3 to allow better learning with class weights
LEARNING_RATE = 1e-4
TEMPERATURE = 5.0
ALPHA = 0.7  # KD weight

# ------------------------
# Knowledge Distillation Loss
# ------------------------
def distillation_loss(y_true, y_pred, teacher_pred, temperature=TEMPERATURE, alpha=ALPHA):
    teacher_soft = tf.nn.softmax(teacher_pred / temperature)
    student_soft = tf.nn.softmax(y_pred / temperature)
    loss_soft = tf.keras.losses.KLDivergence()(teacher_soft, student_soft) * (temperature ** 2)
    loss_hard = tf.keras.losses.CategoricalCrossentropy()(y_true, y_pred)
    return alpha * loss_soft + (1.0 - alpha) * loss_hard

# ------------------------
# Student Model Definition
# ------------------------
def build_student(num_classes, input_shape=(IMG_STUDENT, IMG_STUDENT, 3)):
    inputs = Input(shape=input_shape)
    x = Conv2D(32, (3,3), activation='relu', padding='same')(inputs)
    x = MaxPooling2D((2,2))(x)
    x = Conv2D(64, (3,3), activation='relu', padding='same')(x)
    x = MaxPooling2D((2,2))(x)
    x = Conv2D(128, (3,3), activation='relu', padding='same')(x)
    x = MaxPooling2D((2,2))(x)
    x = Flatten()(x)
    x = Dense(256, activation='relu')(x)
    x = Dropout(0.5)(x)
    outputs = Dense(num_classes, activation='softmax')(x)
    return Model(inputs, outputs, name='student_model')

# ------------------------
# Get all crops from dataset
# ------------------------
def list_crops(dataset_path):
    train_dir = os.path.join(dataset_path, "train")
    crops = set()
    for folder in os.listdir(train_dir):
        if "___" in folder:
            crop_name = folder.split("___")[0]
            crops.add(crop_name)
    return sorted(list(crops))

# ------------------------
# Main training function for selected crop
# ------------------------
def train_student_for_crop(crop_name, dataset_path, teacher_path, all_teacher_classes, output_dir=None):
    print(f"⚡ Training student model for crop: {crop_name}")
    
    # Use custom output directory if provided, otherwise use default
    if output_dir is None:
        output_dir = MODEL_DIR
    os.makedirs(output_dir, exist_ok=True)

    # ------------------------
    # Load teacher model
    # ------------------------
    teacher_base = EfficientNetB0(weights=None, include_top=False, input_shape=(IMG_TEACHER, IMG_TEACHER, 3))
    x = GlobalAveragePooling2D()(teacher_base.output)
    teacher_model = Model(teacher_base.input, Dense(len(all_teacher_classes), activation='softmax')(x))
    teacher_model.load_weights(teacher_path, by_name=True, skip_mismatch=True)
    teacher_model.trainable = False
    print("✅ Teacher model loaded")

    # ------------------------
    # Crop-specific classes
    # ------------------------
    def get_crop_classes(directory, crop):
        classes = [d for d in os.listdir(directory) if d.startswith(crop + "___")]
        if not classes:
            raise ValueError(f"No classes found for crop '{crop}' in {directory}")
        return sorted(classes)  # CRITICAL: Must sort to match prediction order

    train_dir = os.path.join(dataset_path, "train")
    val_dir = os.path.join(dataset_path, "val")

    crop_train_classes = get_crop_classes(train_dir, crop_name)
    crop_val_classes = get_crop_classes(val_dir, crop_name)
    teacher_class_indices = [all_teacher_classes.index(c) for c in crop_train_classes]

    # ------------------------
    # Data generators with augmentation
    # ------------------------
    def filtered_generator(directory, classes, img_size=IMG_STUDENT, batch_size=BATCH_SIZE, shuffle=True, augment=False):
        if augment:
            # Enhanced augmentation for training to help with class imbalance
            datagen = ImageDataGenerator(
                rescale=1./255,
                rotation_range=20,
                width_shift_range=0.2,
                height_shift_range=0.2,
                horizontal_flip=True,
                vertical_flip=True,
                zoom_range=0.2,
                shear_range=0.15,
                fill_mode='nearest'
            )
        else:
            datagen = ImageDataGenerator(rescale=1./255)
        
        generator = datagen.flow_from_directory(
            directory,
            target_size=(img_size, img_size),
            classes=classes,
            batch_size=batch_size,
            class_mode='categorical',
            shuffle=shuffle
        )
        return generator

    train_gen = filtered_generator(train_dir, crop_train_classes, augment=True)
    val_gen = filtered_generator(val_dir, crop_val_classes, shuffle=False, augment=False)

    num_classes = train_gen.num_classes
    student = build_student(num_classes)
    optimizer = Adam(learning_rate=LEARNING_RATE)
    
    # ------------------------
    # Compute class weights to handle imbalance
    # ------------------------
    class_counts = []
    for cls in crop_train_classes:
        cls_path = os.path.join(train_dir, cls)
        count = len([f for f in os.listdir(cls_path) if os.path.isfile(os.path.join(cls_path, f))])
        class_counts.append(count)
    
    print(f"\nClass distribution:")
    for i, (cls, count) in enumerate(zip(crop_train_classes, class_counts)):
        disease = cls.split('___', 1)[1]
        print(f"  {i}: {disease:20} - {count:4} images")
    
    # Compute class weights (inverse frequency)
    class_weights_array = compute_class_weight(
        class_weight='balanced',
        classes=np.arange(num_classes),
        y=np.repeat(np.arange(num_classes), class_counts)
    )
    class_weights = {i: weight for i, weight in enumerate(class_weights_array)}
    
    print(f"\nClass weights (to balance training):")
    for i, weight in class_weights.items():
        disease = crop_train_classes[i].split('___', 1)[1]
        print(f"  {i}: {disease:20} - weight: {weight:.4f}")
    print()

    # ------------------------
    # Training Loop
    # ------------------------
    steps_per_epoch = int(np.ceil(train_gen.samples / BATCH_SIZE))
    val_steps = int(np.ceil(val_gen.samples / BATCH_SIZE))
    best_val_acc = 0.0
    # Save student model consistently inside the models folder
    student_tflite_path = os.path.join(output_dir, f"{crop_name}_student_model.tflite")


    for epoch in range(EPOCHS):
        print(f"\n=== Epoch {epoch+1}/{EPOCHS} ===")
        train_gen.reset()
        epoch_loss = []

        for step in range(steps_per_epoch):
            x_batch, y_batch = next(train_gen)
            x_teacher = tf.image.resize(x_batch, [IMG_TEACHER, IMG_TEACHER])
            teacher_preds_full = teacher_model.predict(x_teacher, verbose=0)
            teacher_preds = tf.gather(teacher_preds_full, teacher_class_indices, axis=1)

            with tf.GradientTape() as tape:
                student_preds = student(x_batch, training=True)
                loss = distillation_loss(y_batch, student_preds, teacher_preds)
                
                # Apply class weights to loss
                sample_weights = tf.reduce_sum(
                    y_batch * tf.constant([class_weights[i] for i in range(num_classes)], dtype=tf.float32),
                    axis=1
                )
                loss = loss * tf.reduce_mean(sample_weights)
            
            grads = tape.gradient(loss, student.trainable_variables)
            optimizer.apply_gradients(zip(grads, student.trainable_variables))
            epoch_loss.append(loss.numpy())

            if step % 20 == 0 or step == 0:
                print(f" Step {step+1}/{steps_per_epoch} - loss: {np.mean(epoch_loss):.4f}")

        # ------------------------
        # Validation
        # ------------------------
        val_acc_metric = tf.keras.metrics.CategoricalAccuracy()
        val_gen.reset()
        for _ in range(val_steps):
            x_val, y_val = next(val_gen)
            preds = student.predict(x_val, verbose=0)
            val_acc_metric.update_state(y_val, preds)
        val_acc = val_acc_metric.result().numpy()
        print(f" Validation accuracy: {val_acc:.4f}")

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            print(f" ✅ New best val_acc: {best_val_acc:.4f}")

    # ------------------------
    # Convert to TFLite
    # ------------------------
    converter = tf.lite.TFLiteConverter.from_keras_model(student)
    tflite_model = converter.convert()
    with open(student_tflite_path, "wb") as f:
        f.write(tflite_model)
    print(f"\n✅ Student model saved as TFLite: {student_tflite_path}")

    return student_tflite_path

# ------------------------
# Example usage
# ------------------------
if __name__ == "__main__":
    dataset_path = "/path/to/PlantVillage"
    teacher_path = "/path/to/teacher_model.h5"

    # Automatically list all crops
    crops = list_crops(dataset_path)
    print("Available crops:", crops)

    # Select crop to train (can be input from user)
    selected_crop = input("Enter crop name to train student model: ").strip()

    # all_teacher_classes: list of all 38 teacher class names
    all_teacher_classes = sorted(os.listdir(os.path.join(dataset_path, "train")))

    tflite_model_path = train_student_for_crop(selected_crop, dataset_path, teacher_path, all_teacher_classes)
    print("✅ Student TFLite model path:", tflite_model_path)