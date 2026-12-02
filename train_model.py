import numpy as np
import os
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense
DATASET_PATH="dataset/COVID-19_Radiography_Dataset"
img_size=224
batch_size=16
datagen=ImageDataGenerator(rescale=1/255,
                           validation_split=0.2)
train_data=datagen.flow_from_directory(
    DATASET_PATH,
    target_size=(img_size,img_size),
    batch_size=batch_size,
    class_mode="categorical",
    subset="training"
)
val_data=datagen.flow_from_directory(
    DATASET_PATH,
    target_size=(img_size,img_size),
    batch_size=batch_size,
    class_mode="categorical",
    subset="validation"
)
model=Sequential([
    Conv2D(32,(3,3),activation="relu",input_shape=(img_size,img_size, 3)),
    MaxPooling2D(2,2),

    Conv2D(64,(3,3),activation="relu"),
    MaxPooling2D(2,2),

    Flatten(),
    Dense(128,activation="relu"),
    Dense(4,activation="softmax")
])
model.compile(optimizer="adam",
              loss="categorical_crossentropy",
              metrics=["accuracy"])
model.fit(train_data,validation_data=val_data, epochs=5)
model.save("ml_model/covid_model.h5")
print("Model saved Successfully!")