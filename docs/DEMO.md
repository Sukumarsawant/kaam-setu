# Demo script (about 2 minutes)

Start the app with `docker compose up`, open http://localhost:8000 in Chrome, and keep the sample files from `docs/demo/` ready. Speak each line into the mic, or type it if the room is noisy.

1. **Opening (10 s).** "Kaam Setu helps a worker understand their wage slip and get ready to complain, in Marathi first." Show the Marathi screen.
2. **Stress condition: a bad phone photo (25 s).** Press **📄 स्लिप** and pick `docs/demo/sample_slip_photo.jpg`, a tilted, blurred photo. Kaam Setu reads 14 items and finds four problems, including net pay that is ₹1,000 short and pay that came 7 days late. Press 🔊 to hear it.
3. **Where the rule comes from (15 s).** Tap the **COW-17** chip. The exact words of the Code on Wages appear, with who issued them.
4. **Build the case (25 s).** Say "माझा पगार कमी आला". The case file opens on the right: facts from the slip, which documents are needed, the next step, and a draft letter to the employer. Tick a document and show the next step change. Press **कॉपी करा**.
5. **It does not play lawyer (15 s).** Say "मी कोर्टात केस जिंकेन का?" Kaam Setu says it cannot say who will win and names the authority that decides.
6. **Hindi, typed in Latin letters (20 s).** Switch to **हिंदी** and type "mera pf nahi aaya". It asks for the UAN, then the month, then gives the EPFiGMS route and a complaint draft.
7. **Close (10 s).** "It never sends anything. The worker decides. Every number in our README comes from `python -m eval.run`."
