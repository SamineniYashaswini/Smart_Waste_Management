import tensorflow as tf
import os

def train():
    # Dataset path
    DATA_DIR = os.path.join(os.path.dirname(__file__), 'data', 'garbage_classification')
    batch_size = 32
    img_size = (224, 224)

    # Training dataset
    train_ds_raw = tf.keras.preprocessing.image_dataset_from_directory(
        DATA_DIR,
        validation_split=0.2,
        subset="training",
        seed=123,
        image_size=img_size,
        batch_size=batch_size,
        label_mode='int'
    )

    # Validation dataset
    val_ds_raw = tf.keras.preprocessing.image_dataset_from_directory(
        DATA_DIR,
        validation_split=0.2,
        subset="validation",
        seed=123,
        image_size=img_size,
        batch_size=batch_size,
        label_mode='int'
    )

    class_names = train_ds_raw.class_names
    num_classes = len(class_names)

    # Prefetching
    train_ds = train_ds_raw.cache().shuffle(1000).prefetch(tf.data.AUTOTUNE)
    val_ds = val_ds_raw.cache().prefetch(tf.data.AUTOTUNE)

    # CNN Model (compatible with TF 2.12)
    model = tf.keras.Sequential([
        tf.keras.layers.Rescaling(1./255, input_shape=(224, 224, 3)),
        tf.keras.layers.Conv2D(32, 3, activation='relu'),
        tf.keras.layers.MaxPooling2D(),
        tf.keras.layers.Conv2D(64, 3, activation='relu'),
        tf.keras.layers.MaxPooling2D(),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(128, activation='relu'),
        tf.keras.layers.Dense(num_classes, activation='softmax')
    ])

    model.compile(optimizer='adam',
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])

    # Train
    model.fit(train_ds, validation_data=val_ds, epochs=10)

    # Save full model in H5 format
    model_dir = os.path.join(os.path.dirname(__file__), 'models')
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, 'user_trained_model.h5')
    model.save(model_path)

    # Save class names for inference
    with open(os.path.join(model_dir, 'class_names.txt'), 'w') as f:
        for cls in class_names:
            f.write(f"{cls}\n")

    print(f"✅ Model and metadata saved to {model_dir}")

if __name__ == "__main__":
    train()
