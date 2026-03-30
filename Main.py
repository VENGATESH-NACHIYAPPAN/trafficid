from flask import Flask, render_template, flash, request, session
from flask import render_template, redirect, url_for, request

import mysql.connector
import datetime
import time
import easyocr

app = Flask(__name__)
app.config['DEBUG']
app.config['SECRET_KEY'] = '7d441f27d441f27567d441f2b6176a'


@app.route("/")
def homepage():
    return render_template('index.html')


@app.route("/Home")
def Home():
    return render_template('index.html')


@app.route("/AdminLogin")
def AdminLogin():
    return render_template('AdminLogin.html')


@app.route("/UserLogin")
def UserLogin():
    return render_template('UserLogin.html')


@app.route("/NewUser")
def NewUser():
    return render_template('NewUser.html')


@app.route("/adminlogin", methods=['GET', 'POST'])
def adminlogin():
    error = None
    if request.method == 'POST':
        if request.form['uname'] == 'admin' and request.form['password'] == 'admin':
            conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
            cursor = conn.cursor()
            cur = conn.cursor()
            cur.execute("SELECT * FROM regtb")
            data = cur.fetchall()
            return render_template('AdminHome.html', data=data)

        else:
            return render_template('index.html', error=error)


@app.route("/AdminHome")
def AdminHome():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
    cursor = conn.cursor()
    cur = conn.cursor()
    cur.execute("SELECT * FROM regtb")
    data = cur.fetchall()
    return render_template('AdminHome.html', data=data)


@app.route("/remove")
def remove():
    did = request.args.get('did')

    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
    cursor = conn.cursor()
    cursor.execute("delete from regtb  where Id='" + did + "' ")
    conn.commit()
    conn.close()

    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
    # cursor = conn.cursor()
    cur = conn.cursor()
    cur.execute("SELECT * FROM regtb ")
    data = cur.fetchall()

    return render_template('AdminHome.html', data=data)


@app.route("/Report")
def Report():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')

    cur = conn.cursor()
    cur.execute("SELECT * FROM entrytb")
    data = cur.fetchall()
    return render_template('AdminReport.html', data=data)


@app.route("/Reward")
def Reward():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
    cursor = conn.cursor()
    cursor.execute(
        "Truncate  Table rewardtb ")
    conn.commit()
    conn.close()


    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
    cursor = conn.cursor()
    cursor.execute("select * from regtb")
    data = cursor.fetchall()
    for x1 in data:
        vno = str(x1[1])
        fname = str(x1[2])
        email = str(x1[5])
        mob = str(x1[6])

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
        cursor = conn.cursor()
        cursor.execute("SELECT * from entrytb where VehicleNo='" + vno + "' ")
        data = cursor.fetchone()
        if data is None:
            conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
            cursor = conn.cursor()
            cursor.execute(
                "insert into rewardtb values('','" + vno + "','" + fname + "','" + email + "','" + mob + "')")
            conn.commit()
            conn.close()

    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')

    cur = conn.cursor()
    cur.execute("SELECT * FROM rewardtb")
    data = cur.fetchall()
    return render_template('Reward.html', data=data)


import cv2
import re
import mysql.connector




@app.route("/Verify")
def Verify():
    import cv2
    from ultralytics import YOLO

    # Load the YOLOv8 model
    model = YOLO('runs/detect/bhelmet/weights/best.pt')
    # Open the video file
    cap = cv2.VideoCapture(0)
    dd1 = 0
    dd2 = 0

    # Loop through the video frames
    while cap.isOpened():
        # Read a frame from the video
        success, frame = cap.read()

        if success:
            # Run YOLOv8 inference on the frame
            results = model(frame, conf=0.4)
            for result in results:
                if result.boxes:
                    box = result.boxes[0]
                    class_id = int(box.cls)
                    object_name = model.names[class_id]
                    print(object_name)

                    if object_name == 'Without Helmet':
                        dd1 += 1

                    if dd1 == 100:
                        cap.release()
                        cv2.destroyAllWindows()

                        return vv()

                    if object_name == 'With Helmet':
                        dd2 += 1

                    if dd2 == 100:
                        cap.release()
                        cv2.destroyAllWindows()

                        alert = "helmet Found..! "
                        return render_template('goback.html', data=alert)
            # Visualize the results on the frame
            annotated_frame = results[0].plot()

            # Display the annotated frame
            cv2.imshow("YOLO11 Inference", annotated_frame)

            # Break the loop if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    # Release the video capture object and close the display window
    cap.release()
    cv2.destroyAllWindows()


def vv():
    session['vno'] = ''

    count = 0
    reader = easyocr.Reader(['en'])

    cap = cv2.VideoCapture(0)
    while (True):

        ret, img = cap.read()
        if ret == True:
            count += 1
            print(count)

            if count < 50:
                cv2.imshow('original video', img)
                if cv2.waitKey(25) & 0xFF == ord('q'):
                    break

                result = reader.readtext(img)
                for detection in result:
                    vno = re.sub(r"[^a-zA-Z0-9]", "", detection[1])
                    print(vno)
                    ts = time.time()
                    date = datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
                    timeStamp = datetime.datetime.fromtimestamp(ts).strftime('%H:%M:%S')

                    conn = mysql.connector.connect(user='root', password='', host='localhost',
                                                   database='1numberhelmetdb')
                    cursor = conn.cursor()
                    cursor.execute("select * from regtb where VehicleNo='" + str(vno) + "' ")
                    data = cursor.fetchone()
                    if data is None:
                        print("VehilceNo Not Found")

                    else:
                        unm = data[8]
                        mob = data[6]
                        conn = mysql.connector.connect(user='root', password='', host='localhost',
                                                       database='1numberhelmetdb')
                        cursor = conn.cursor()
                        cursor.execute(
                            "select * from entrytb where Date='" + str(date) + "' and VehicleNo='" + str(vno) + "'")
                        data = cursor.fetchone()
                        if data is None:
                            conn = mysql.connector.connect(user='root', password='', host='localhost',
                                                           database='1numberhelmetdb')
                            cursor = conn.cursor()
                            cursor.execute(
                                "insert into entrytb values('','" + str(vno) + "','" + unm + "','" + str(
                                    date) + "','" + str(
                                    timeStamp) + "','500','NotPaid')")
                            conn.commit()
                            conn.close()
                            print("Fine Amount Info Saved")

                            sendmsg(mob, " Fine Amount For Helmet Not Wearing  RS.500")

                            vnoo = vno
                            cap.release()
                            cv2.destroyAllWindows()

                            conn = mysql.connector.connect(user='root', password='', host='localhost',
                                                           database='1numberhelmetdb')
                            # cursor = conn.cursor()
                            cur = conn.cursor()
                            cur.execute("SELECT * FROM entrytb ")
                            data = cur.fetchall()

                            return render_template('AdminReport.html', data=data)

                        else:
                            cap.release()
                            cv2.destroyAllWindows()
                            return "Already Fine Amount Info Saved"


            else:

                cv2.imwrite("alert.jpg", img)
                sendmail()
                cap.release()
                cv2.destroyAllWindows()
                return "Numberplate  Not Found!"

    cap.release()
    cv2.destroyAllWindows()
    return render_template('AdminHome.html')

    # if(session['vno'] !=''):


def sendmail():
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText
    from email.mime.base import MIMEBase
    from email import encoders

    fromaddr = "projectmailm@gmail.com"
    toaddr = "eraikalyanam04@gmail.com"

    # instance of MIMEMultipart
    msg = MIMEMultipart()

    # storing the senders email address
    msg['From'] = fromaddr

    # storing the receivers email address
    msg['To'] = toaddr

    # storing the subject
    msg['Subject'] = "Alert"

    # string to store the body of the mail
    body = "Helmet  Detection"

    # attach the body with the msg instance
    msg.attach(MIMEText(body, 'plain'))

    # open the file to be sent
    filename = "alert.jpg"
    attachment = open("alert.jpg", "rb")

    # instance of MIMEBase and named as p
    p = MIMEBase('application', 'octet-stream')

    # To change the payload into encoded form
    p.set_payload((attachment).read())

    # encode into base64
    encoders.encode_base64(p)

    p.add_header('Content-Disposition', "attachment; filename= %s" % filename)

    # attach the instance 'p' to instance 'msg'
    msg.attach(p)

    # creates SMTP session
    s = smtplib.SMTP('smtp.gmail.com', 587)

    # start TLS for security
    s.starttls()

    # Authentication
    s.login(fromaddr, "qmgn xecl bkqv musr")

    # Converts the Multipart msg into a string
    text = msg.as_string()

    # sending the mail
    s.sendmail(fromaddr, toaddr, text)

    # terminating the session
    s.quit()


@app.route("/newsuer", methods=['GET', 'POST'])
def newsuer():
    if request.method == 'POST':
        vno = request.form['vno']
        name = request.form['name']
        gender = request.form['gender']
        Age = request.form['Age']
        email = request.form['email']
        pnumber = request.form['pnumber']
        address = request.form['address']
        uname = request.form['uname']
        password = request.form['password']

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
        cursor = conn.cursor()
        cursor.execute(
            "insert into regtb values('','" + vno + "','" + name + "','" + gender + "','" + Age + "','" + email + "','" + pnumber + "','" + address + "','" + uname + "','" + password + "')")
        conn.commit()
        conn.close()

    return render_template("UserLogin.html")


@app.route("/AUserSearch", methods=['GET', 'POST'])
def AUserSearch():
    if request.method == 'POST':
        date = request.form['date']

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
        cur = conn.cursor()
        cur.execute("SELECT * FROM entrytb where date='" + date + "'")
        data = cur.fetchall()

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
        cursor = conn.cursor()
        cursor.execute("SELECT  *  FROM entrytb where  date='" + date + "' and Status !='Paid' ")
        data1 = cursor.fetchall()

        for i in data1:
            uname = i[2]

            conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
            cursor = conn.cursor()
            cursor.execute("SELECT  *  FROM regtb where  username='" + uname + "'")
            data11 = cursor.fetchone()

            if data11:
                mobile = data11[6]
                print(mobile)
                sendmsg(mobile, "Licence's Blocked More Info visit RTO")

        return render_template('AdminReport.html', data=data)


global vno
global Email


def examvales1():
    vvno = session['vno']
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
    cursor = conn.cursor()
    cursor.execute("SELECT  *  FROM regtb where  VehicleNo	='" + vvno + "'")
    data = cursor.fetchone()

    if data:
        vno = data[0]
        Email = data[4]


    else:
        return 'Incorrect username / password !'
    return vno, Email


def sendmsg(targetno, message):
    import requests
    requests.post(
        "http://sms.creativepoint.in/api/push.json?apikey=6555c521622c1&route=transsms&sender=FSSMSS&mobileno=" + targetno + "&text=Dear customer your msg is " + message + "  Sent By FSMSG FSSMSS")


@app.route("/userlogin", methods=['GET', 'POST'])
def userlogin():
    error = None
    if request.method == 'POST':
        username = request.form['uname']
        password = request.form['password']
        session['uname'] = request.form['uname']

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
        cursor = conn.cursor()
        cursor.execute("SELECT * from regtb where username='" + username + "' and Password='" + password + "'")
        data = cursor.fetchone()
        if data is None:
            alert = 'Username or Password is wrong'
            return render_template('goback.html', data=alert)
        else:

            conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
            # cursor = conn.cursor()
            cur = conn.cursor()
            cur.execute("SELECT * FROM regtb where username='" + username + "' and Password='" + password + "'")
            data = cur.fetchall()

            return render_template('UserHome.html', data=data)


@app.route("/UserHome")
def UserHome():
    uname = session['uname']

    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
    # cursor = conn.cursor()
    cur = conn.cursor()
    cur.execute("SELECT * FROM regtb where username='" + uname + "' ")
    data = cur.fetchall()
    return render_template('UserHome.html', data=data)


@app.route("/UserReport")
def UserReport():
    uname = session['uname']

    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
    # cursor = conn.cursor()
    cur = conn.cursor()
    cur.execute("SELECT * FROM  entrytb where username='" + uname + "' and Status !='Paid' ")
    data = cur.fetchall()
    return render_template('UserReport.html', data=data)


@app.route("/UserSearch", methods=['GET', 'POST'])
def UserSearch():
    if request.method == 'POST':
        date = request.form['date']
        uname = session['uname']

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')

        cur = conn.cursor()
        cur.execute("SELECT * FROM entrytb where UserName='" + uname + "' and  date='" + date + "'")
        data = cur.fetchall()

        return render_template('UserReport.html', data=data)


@app.route("/pay")
def pay():
    did = request.args.get('did')
    session['bid'] = did

    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
    cursor = conn.cursor()
    cursor.execute("SELECT  FineAmount  FROM  entrytb where  id	='" + did + "'")
    data = cursor.fetchone()

    if data:
        Amt = data[0]

    return render_template('Payment.html', Amount=Amt)


@app.route("/Payment", methods=['GET', 'POST'])
def Payment():
    did = session['bid']
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
    cursor = conn.cursor()
    cursor.execute("Update  entrytb set Status='Paid' where id='" + did + "'")
    conn.commit()
    conn.close()

    alert = "Payment Sucessful! "
    return render_template('goback.html', data=alert)


@app.route("/numupdate", methods=['GET', 'POST'])
def numupdate():
    if request.method == 'POST':
        num = request.form['num']
        uname = session['uname']

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
        cursor = conn.cursor()
        cursor.execute("Update regtb set VehicleNo='" + num + "' where Username='" + uname + "'")
        conn.commit()
        conn.close()

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='1numberhelmetdb')
        # cursor = conn.cursor()
        cur = conn.cursor()
        cur.execute("SELECT * FROM regtb where UserName='" + uname + "' ")
        data = cur.fetchall()

        return render_template('UserHome.html', data=data)


if __name__ == '__main__':
    app.run(debug=True, use_reloader=True)
