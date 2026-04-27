from django.shortcuts import render, redirect
from pymongo import MongoClient

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")
db = client["citizen_portal"]

users = db["users"]
requests_col = db["requests"]

# ---------------- REGISTER ----------------
def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        role = request.POST.get("role")

        if users.find_one({"username": username}):
            return render(request, "register.html", {"error": "Username exists"})

        users.insert_one({
            "username": username,
            "password": password,
            "role": role
        })

        return redirect('/login')

    return render(request, "register.html")


# ---------------- LOGIN ----------------
def login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = users.find_one({
            "username": username,
            "password": password
        })

        if user:
            request.session['user'] = username
            request.session['role'] = user['role']
            return redirect('/dashboard')
        else:
            return render(request, "login.html", {"error": "Invalid login"})

    return render(request, "login.html")


# ---------------- DASHBOARD ----------------
def dashboard(request):
    user = request.session.get('user')
    role = request.session.get('role')

    if not user:
        return redirect('/login')

    if role == "customer":
        data = requests_col.find({"username": user})
    else:
        data = requests_col.find()

    return render(request, "dashboard.html", {
        "data": data,
        "role": role
    })


# ---------------- ADD REQUEST ----------------
def add_request(request):
    if request.method == "POST":
        req_id = request.POST.get("request_id")

        if requests_col.find_one({"request_id": req_id}):
            return render(request, "add.html", {"error": "ID exists"})

        requests_col.insert_one({
            "request_id": req_id,
            "username": request.session.get('user'),
            "issue": request.POST.get("issue"),
            "location": request.POST.get("location"),
            "status": "Pending"
        })

        return redirect('/dashboard')

    return render(request, "add.html")


# ---------------- UPDATE ----------------
def update(request, req_id):
    if request.session.get('role') == "office":
        requests_col.update_one(
            {"request_id": req_id},
            {"$set": {"status": "Resolved"}}
        )
    return redirect('/dashboard')


# ---------------- DELETE ----------------
def delete(request, req_id):
    role = request.session.get('role')
    user = request.session.get('user')

    if role == "customer":
        requests_col.delete_one({
            "request_id": req_id,
            "username": user
        })
    else:
        requests_col.delete_one({"request_id": req_id})

    return redirect('/dashboard')


# ---------------- LOGOUT ----------------
def logout(request):
    request.session.flush()
    return redirect('/login')
