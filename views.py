import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
import os
from django.contrib.auth import authenticate,login,logout
from django.shortcuts import render,redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from .forms import PatientForm
from .models import Patient, Prediction

def predict_covid(request):
    result = None
    confidence = None

    if request.method == "POST":

        img_file = request.FILES["image"]

        path = "media/" + img_file.name

        with open(path, "wb+") as f:
            for chunk in img_file.chunks():
                f.write(chunk)

        img = image.load_img(
            path,
            target_size=(224, 224)
        )

        img_array = image.img_to_array(img)

        img_array = np.expand_dims(
            img_array,
            axis=0
        ) / 255.0
model=load_model("ml_model/covid_model.h5")
        # Model prediction
        predictions = model.predict(img_array, verbose=0)[0]

        print("MODEL OUTPUT:", predictions)

        # 4 classes
        class_names = [
            "COVID",
            "Lung Opacity",
            "NORMAL",
            "Viral Pneumonia"
        ]

        class_index = np.argmax(predictions)

        result = class_names[class_index]

        confidence = float(predictions[class_index]) * 100

    return render(
        request,
        "predict.html",
        {
            "result": result,
            "confidence": confidence
        }
    )
def home(request):
    return render(request,"home.html")
def login_page(request):
    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid Username or Password")

    return render(request, "login.html")
def register_page(request):
    if request.method=="POST":
        fullname=request.POST.get("fullname")
        username=request.POST.get("username")
        email=request.POST.get("email")
        password=request.POST.get("password")
        confirm_password=request.POST.get("confirm_password")
        if password !=confirm_password:
            messages.error(request,"Passwords do not match")
            return redirect("register")
        if User.objects.filter(username=username).exists():
            messages.error(request,"Username already exists")
            return redirect("register")
        User.objects.create_user(
            first_name=fullname,
            username=username,
            email=email,
            password=password
        )
        messages.success(request,"Registration Successful")
        return redirect("login")
    return render(request,"register.html")

def dashboard(request):
    total_patients = Patient.objects.count()
    total_predictions = Prediction.objects.count()

    covid_count = Prediction.objects.filter(result="COVID").count()
    normal_count = Prediction.objects.filter(result="NORMAL").count()
    viral_count = Prediction.objects.filter(result="Viral Pneumonia").count()
    opacity_count = Prediction.objects.filter(result="Lung Opacity").count()

    return render(request, "dashboard.html", {
        "total_patients": total_patients,
        "total_predictions": total_predictions,
        "covid_positive": covid_count,
        "covid_count": covid_count,
        "normal_count": normal_count,
        "viral_count": viral_count,
        "opacity_count": opacity_count,
    })
def add_patient(request):

    if request.method == "POST":
        form = PatientForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("/dashboard/")
        else:
            print(form.errors)
    form=PatientForm()

    return render(request, "add_patient.html", {"form": form})
from .models import Patient

def patient_list(request):
    patients = Patient.objects.all()
    return render(request, "patient_list.html", {"patients": patients})
def delete_patient(request, id):
    patient = Patient.objects.get(id=id)
    patient.delete()
    return redirect("patient_list")
def edit_patient(request, id):
    patient = Patient.objects.get(id=id)
    form = PatientForm(instance=patient)

    if request.method == "POST":
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            return redirect("patient_list")

    return render(request, "edit_patient.html", {"form": form})
def logout_user(request):
    logout(request)
    return redirect("login")

def prediction_history(request):
    predictions = Prediction.objects.all().order_by("-created_at")
    return render(request, "prediction_history.html", {
        "predictions": predictions
    })


def download_pdf(request):

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="Prediction_Report.pdf"'

    pdf = canvas.Canvas(response)

    pdf.setTitle("COVID Detection Report")

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(170, 800, "COVID Detection AI Report")

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(30, 770, "Patient")
    pdf.drawString(180, 770, "Result")
    pdf.drawString(310, 770, "Confidence")
    pdf.drawString(430, 770, "Date")

    y = 745

    predictions = Prediction.objects.all().order_by("-created_at")

    for p in predictions:

        pdf.setFont("Helvetica", 10)

        pdf.drawString(30, y, str(p.patient.name))
        pdf.drawString(180, y, p.result)
        pdf.drawString(310, y, f"{p.confidence:.2f}%")
        pdf.drawString(430, y, p.created_at.strftime("%d-%m-%Y"))

        y -= 20

        if y < 50:
            pdf.showPage()
            y = 800

    pdf.save()

    return response
