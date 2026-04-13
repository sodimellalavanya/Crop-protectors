"""
Teacher Model Training Script for PlantVillage Dataset
=======================================================
This script trains an EfficientNetB3 teacher model on the full PlantVillage dataset.

Platform Options:
1. Kaggle Notebook (Recommended - Free GPU)
   - Go to https://www.kaggle.com/
   - Create new notebook
   - Add PlantVillage dataset: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
   - Enable GPU: Settings > Accelerator > GPU
   - Copy this code and run

2. Google Colab (Free GPU)
   - Go to https://colab.research.google.com/
   - Runtime > Change runtime type > GPU
   - Upload dataset or mount Google Drive
   - Copy this code and run

3. Local Machine (Requires GPU)
   - Ensure TensorFlow GPU is installed
   - Run: python backend/train_teacher.py
"""

import os
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D
from tensorflow.keras.applications import EfficientNetB3
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
import matplotlib.pyplot as plt

# ============================================================
# CONFIGURATION - Adjust these paths based on your platform
# ============================================================

# For Kaggle (PlantVillage dataset has color/grayscale/segmented subdirectories):
# Using all three directories for maximum data diversity
DATASET_BASE_PATH = '/kaggle/input/plantvillage-dataset'
DATASET_PATHS = [
    '/kaggle/input/plantvillage-dataset/color',
    '/kaggle/input/plantvillage-dataset/grayscale',
    '/kaggle/input/plantvillage-dataset/segmented'
]
OUTPUT_MODEL_PATH = '/kaggle/working/efficientnetb3_plantvillage_teacher.h5'

# For Google Colab (uncomment if using Colab):
# DATASET_BASE_PATH = '/content/plantvillage-dataset'
# DATASET_PATHS = ['/content/plantvillage-dataset/color', '/content/plantvillage-dataset/grayscale', '/content/plantvillage-dataset/segmented']
# OUTPUT_MODEL_PATH = '/content/efficientnetb3_plantvillage_teacher.h5'

# For Local Machine (uncomment if running locally):
# DATASET_BASE_PATH = '../plantvillage-dataset'
# DATASET_PATHS = ['../plantvillage-dataset/color', '../plantvillage-dataset/grayscale', '../plantvillage-dataset/segmented']
# OUTPUT_MODEL_PATH = '../models/efficientnetb3_plantvillage_teacher.h5'

# Training parameters
IMG_SIZE = 300
BATCH_SIZE = 32
INITIAL_EPOCHS = 10  # Train classifier head
FINE_TUNE_EPOCHS = 30  # Fine-tune full model
LEARNING_RATE_INITIAL = 1e-3
LEARNING_RATE_FINETUNE = 1e-5

# ============================================================
# CHECK GPU AVAILABILITY
# ============================================================
print("=" * 70)
print("SYSTEM INFORMATION")
print("=" * 70)
print(f"TensorFlow Version: {tf.__version__}")
print(f"GPU Available: {tf.config.list_physical_devices('GPU')}")
print(f"Number of GPUs: {len(tf.config.list_physical_devices('GPU'))}")
print("=" * 70)

# ============================================================
# DATA PREPARATION - COMBINING MULTIPLE DATASETS
# ============================================================
print("\n" + "=" * 70)
print("DATA PREPARATION - COMBINING COLOR, GRAYSCALE & SEGMENTED")
print("=" * 70)

# Verify all dataset paths exist
for path in DATASET_PATHS:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset directory not found: {path}")
    print(f"✓ Found: {path}")

# Data augmentation for training
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    zoom_range=0.15,
    width_shift_range=0.1,
    height_shift_range=0.1,
    horizontal_flip=True,
    fill_mode='nearest',
    validation_split=0.2  # 80% train, 20% validation
)

val_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2
)

# Create generators for each dataset type
print("\nCreating data generators for each dataset type...")
train_generators = []
val_generators = []

for dataset_path in DATASET_PATHS:
    dataset_name = os.path.basename(dataset_path)
    print(f"\n  Processing {dataset_name} dataset...")
    
    train_gen = train_datagen.flow_from_directory(
        dataset_path,
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE // len(DATASET_PATHS),  # Split batch across datasets
        class_mode='categorical',
        shuffle=True,
        color_mode='rgb',  # Convert grayscale to RGB automatically
        subset='training'
    )
    
    val_gen = val_datagen.flow_from_directory(
        dataset_path,
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE // len(DATASET_PATHS),
        class_mode='categorical',
        shuffle=False,
        color_mode='rgb',
        subset='validation'
    )
    
    train_generators.append(train_gen)
    val_generators.append(val_gen)
    print(f"    ✓ {dataset_name}: {train_gen.samples} training, {val_gen.samples} validation samples")

# Custom generator to combine multiple data sources
class MultiDatasetGenerator(tf.keras.utils.Sequence):
    def __init__(self, generators):
        self.generators = generators
        self.num_classes = generators[0].num_classes
        self.samples = sum(gen.samples for gen in generators)
        self.class_indices = generators[0].class_indices
        
    def __len__(self):
        return max(len(gen) for gen in self.generators)
    
    def __getitem__(self, index):
        # Get batches from all generators and combine them
        batches_x = []
        batches_y = []
        
        for gen in self.generators:
            if index < len(gen):
                x, y = gen[index]
                batches_x.append(x)
                batches_y.append(y)
        
        # Concatenate batches
        combined_x = tf.concat(batches_x, axis=0)
        combined_y = tf.concat(batches_y, axis=0)
        
        return combined_x, combined_y
    
    def on_epoch_end(self):
        for gen in self.generators:
            gen.on_epoch_end()

# Create combined generators
train_generator = MultiDatasetGenerator(train_generators)
val_generator = MultiDatasetGenerator(val_generators)

num_classes = train_generator.num_classes
print(f"\n{'='*70}")
print(f"✓ Total training samples: {train_generator.samples}")
print(f"✓ Total validation samples: {val_generator.samples}")
print(f"✓ Number of classes: {num_classes}")
print(f"✓ Class names: {list(train_generator.class_indices.keys())[:5]}... (showing first 5)")
print(f"✓ Combined datasets: {len(DATASET_PATHS)} (color + grayscale + segmented)")
print(f"{'='*70}")

# ============================================================
# BUILD TEACHER MODEL
# ============================================================
print("\n" + "=" * 70)
print("BUILDING TEACHER MODEL")
print("=" * 70)

# Load EfficientNetB3 with ImageNet weights
base_model = EfficientNetB3(
    weights='imagenet',
    include_top=False,
    input_shape=(IMG_SIZE, IMG_SIZE, 3)  # ← CRITICAL: 3 channels for RGB
)

# Freeze base model initially
base_model.trainable = False

# Add classification head
x = base_model.output
x = GlobalAveragePooling2D()(x)
output = Dense(num_classes, activation='softmax', name='predictions')(x)

model = Model(inputs=base_model.input, outputs=output, name='teacher_efficientnetb3')

print(f"✓ Model built successfully")
print(f"  Input shape: {model.input_shape}")
print(f"  Output shape: {model.output_shape}")
print(f"  Total parameters: {model.count_params():,}")
print(f"  Trainable parameters: {sum([tf.size(w).numpy() for w in model.trainable_weights]):,}")

# ============================================================
# PHASE 1: TRAIN CLASSIFIER HEAD
# ============================================================
print("\n" + "=" * 70)
print("PHASE 1: TRAINING CLASSIFIER HEAD (Base Frozen)")
print("=" * 70)

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE_INITIAL),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Callbacks
early_stop = EarlyStopping(
    monitor='val_loss',
    patience=5,
    restore_best_weights=True,
    verbose=1
)

reduce_lr = ReduceLROnPlateau(
    monitor='val_loss',
    factor=0.5,
    patience=3,
    min_lr=1e-7,
    verbose=1
)

# Train classifier head
history_phase1 = model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=INITIAL_EPOCHS,
    callbacks=[early_stop, reduce_lr],
    verbose=1
)

print(f"\n✓ Phase 1 complete")
print(f"  Best validation accuracy: {max(history_phase1.history['val_accuracy']):.4f}")

# ============================================================
# PHASE 2: FINE-TUNE FULL MODEL
# ============================================================
print("\n" + "=" * 70)
print("PHASE 2: FINE-TUNING FULL MODEL (All Layers Unfrozen)")
print("=" * 70)

# Unfreeze all layers
base_model.trainable = True

# Recompile with lower learning rate
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE_FINETUNE),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

print(f"✓ Model unfrozen")
print(f"  Trainable parameters: {sum([tf.size(w).numpy() for w in model.trainable_weights]):,}")

# Create output directory if needed
os.makedirs(os.path.dirname(OUTPUT_MODEL_PATH) or '.', exist_ok=True)

checkpoint = ModelCheckpoint(
    OUTPUT_MODEL_PATH,
    monitor='val_accuracy',
    save_best_only=True,
    verbose=1
)

# Fine-tune full model
history_phase2 = model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=FINE_TUNE_EPOCHS,
    callbacks=[early_stop, reduce_lr, checkpoint],
    verbose=1
)

print(f"\n✓ Phase 2 complete")
print(f"  Best validation accuracy: {max(history_phase2.history['val_accuracy']):.4f}")

# ============================================================
# SAVE FINAL MODEL
# ============================================================
print("\n" + "=" * 70)
print("SAVING MODEL")
print("=" * 70)

model.save(OUTPUT_MODEL_PATH)
print(f"✓ Teacher model saved to: {OUTPUT_MODEL_PATH}")

# Model size
model_size_mb = os.path.getsize(OUTPUT_MODEL_PATH) / (1024 * 1024)
print(f"✓ Model size: {model_size_mb:.2f} MB")

# ============================================================
# PLOT TRAINING HISTORY
# ============================================================
print("\n" + "=" * 70)
print("TRAINING VISUALIZATION")
print("=" * 70)

# Combine histories
all_accuracy = history_phase1.history['accuracy'] + history_phase2.history['accuracy']
all_val_accuracy = history_phase1.history['val_accuracy'] + history_phase2.history['val_accuracy']
all_loss = history_phase1.history['loss'] + history_phase2.history['loss']
all_val_loss = history_phase1.history['val_loss'] + history_phase2.history['val_loss']

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))

# Accuracy plot
ax1.plot(all_accuracy, label='Training Accuracy', linewidth=2)
ax1.plot(all_val_accuracy, label='Validation Accuracy', linewidth=2)
ax1.axvline(x=len(history_phase1.history['accuracy']), color='red', linestyle='--', label='Fine-tuning starts')
ax1.set_title('Model Accuracy', fontsize=14, fontweight='bold')
ax1.set_xlabel('Epoch')
ax1.set_ylabel('Accuracy')
ax1.legend()
ax1.grid(True, alpha=0.3)

# Loss plot
ax2.plot(all_loss, label='Training Loss', linewidth=2)
ax2.plot(all_val_loss, label='Validation Loss', linewidth=2)
ax2.axvline(x=len(history_phase1.history['loss']), color='red', linestyle='--', label='Fine-tuning starts')
ax2.set_title('Model Loss', fontsize=14, fontweight='bold')
ax2.set_xlabel('Epoch')
ax2.set_ylabel('Loss')
ax2.legend()
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(OUTPUT_MODEL_PATH.replace('.h5', '_training_history.png'), dpi=150, bbox_inches='tight')
print(f"✓ Training plot saved to: {OUTPUT_MODEL_PATH.replace('.h5', '_training_history.png')}")
plt.show()

# ============================================================
# FINAL SUMMARY
# ============================================================
print("\n" + "=" * 70)
print("TRAINING COMPLETE!")
print("=" * 70)
print(f"✓ Teacher model: {OUTPUT_MODEL_PATH}")
print(f"✓ Model size: {model_size_mb:.2f} MB")
print(f"✓ Input shape: {model.input_shape}")
print(f"✓ Output classes: {num_classes}")
print(f"✓ Final validation accuracy: {all_val_accuracy[-1]:.4f}")
print(f"✓ Best validation accuracy: {max(all_val_accuracy):.4f}")
print("\n📋 Next Steps:")
print("   1. Download the .h5 file from Kaggle/Colab output")
print("   2. Place it in: d:\\Main_Project\\models\\efficientnetb3_plantvillage_teacher.h5")
print("   3. Run student training: python backend/train_student.py")
print("=" * 70)
