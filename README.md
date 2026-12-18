# PocketBook REST • មេរៀន JSON CRUD

## សម្រាប់អ្នកដែលភ្ជាប់ PostgreSQL រួចហើយ

1. បិទ Flask ចាស់ដោយ Ctrl+C។ Extract ZIP ក្នុងថតថ្មី។ ចម្លងតែ .env ចាស់មកក្បែរ app.py ថ្មី។ ប្រើ DB_NAME=Pocketbook និង DB_USER=pocket_user ដដែល។ កុំរត់ migrate.py ម្ដងទៀត។
2. បើក Terminal ក្នុងថតថ្មី រត់ python -m pip install -r requirements.txt រួច python app.py ឬប្រើ Start.bat។
3. បើក http://127.0.0.1:5051/api/entries/3 ដើម្បីអាន ID 3។ បើគ្មាន ID នេះ សាក /api/entries ។
4. Postman → Import → files → PocketBook-CRUD.postman_collection.json → Run → Functional → Local → 1 iteration → Start run។ បើក cookies ហើយជ្រើសទាំង ៨ តាមលំដាប់។
5. ពិនិត្យ 8 Passed។ លេខ 404 ចុងក្រោយបញ្ជាក់ថា ID សាកល្បងត្រូវបានលុប។ បើបញ្ឈប់មុនជំហាន ៧ អាចនៅសល់ជួរសាកល្បង។ មើល ID ក្នុង response លេខ ៣ មុនសម្រេចលុប។

## ហាត់ដោយដៃ

GET /api/session យក csrf_token។ សម្រាប់ POST, PUT និង DELETE ផ្ញើ header X-CSRF-Token ជាមួយតម្លៃនោះ និងប្រើ session cookie ដដែល។ ពេល restart server ត្រូវយក token ថ្មី។ Collection Runner ធ្វើវាស្វ័យប្រវត្តិ។ ប្រើតែលើម៉ាស៊ីនផ្ទាល់ខ្លួន ព្រោះគ្មាន login។

GET /api/entries អានទាំងអស់។ បន្ថែម ?month=2026-12 ដើម្បីជ្រើសខែ។
POST /api/entries → Body → raw → JSON

~~~json
{"day":"2026-12-18","kind":"Expense","category":"Food","amount":"12.50"}
~~~

201 មានន័យថាបង្កើតបាន។ ចម្លង id ថ្មីមកជំនួស {id} ខាងក្រោម។ ប្រើតែ ID សាកល្បង។
- GET /api/entries/{id} → 200
- PUT /api/entries/{id} ផ្ញើ fields ទាំង ៤ ដូច POST ដោយប្ដូរ amount ទៅ "15.75" → 200
- DELETE /api/entries/{id} → 204 គ្មាន body
- GET /api/entries/{id} → 404

400 ពិនិត្យ fields, 403 ពិនិត្យ session/token, 415 ជ្រើស JSON។ amount ជាដុល្លារ។ ក្នុង PostgreSQL 12.50 ត្រូវបានរក្សាជា 1250 cents។ លំហាត់បន្ថែម កែ amount ក្នុង POST ដោយដៃទៅ "0" ហើយពិនិត្យថា API ផ្ដល់ 400 និងគ្មានជួរថ្មី។

---

# PocketBook • Flask + PostgreSQL

## Windows • ចាប់ផ្ដើម

1. ប្រើ Python 3.10+ និង PostgreSQL។ ក្នុង pgAdmin បើក Query Tool ក្នុង Database ដែលចង់ប្រើ រួចរត់ SELECT current_database(), inet_server_port(); ដើម្បីមើលឈ្មោះនិង port។ បើគ្មាន Database សូមបង្កើត Pocketbook ជាមុន។ User ត្រូវមានសិទ្ធិបង្កើតតារាងក្នុង public។
2. បិទកម្មវិធីចាស់ដោយ Ctrl+C។ Extract All ទៅថតថ្មី។ ចម្លង pocket.sqlite3 ពីថតចាស់មកក្បែរ app.py ថ្មី បើចង់ផ្ទេរទិន្នន័យ។ ទុកឯកសារដើមជាបម្រុង។
3. ចុច Start.bat ពីរដង។ ក្នុង Notepad ជំនួស CHANGE_ME ដោយ password របស់ PostgreSQL។ ពិនិត្យ DB_USER, DB_PORT និង DB_NAME ឱ្យត្រូវ រួច Save និងបិទ Notepad។ បើខុស សូមកែ .env រួចបើក Start.bat ម្ដងទៀត។
4. ចុច Y ដើម្បីផ្ទេរ ឬ N ដើម្បីរំលង។ ការផ្ទេរអាន SQLite តែប៉ុណ្ណោះ ហើយឈប់បើ entries ឬ budgets មានទិន្នន័យរួច។ បើបានផ្ទេររួច ហើយវាសួរម្ដងទៀត ចុច N។
5. បើក http://127.0.0.1:5051 ជ្រើសខែដែលមានទិន្នន័យ ហើយចុច View month។ បើក check.sql ក្នុង pgAdmin ដើម្បីពិនិត្យ។ ចុច Ctrl+C ដើម្បីបញ្ឈប់។

## VS Code Terminal • បើមិនប្រើ Start.bat

ចម្លង .env.example ជា .env ហើយកែតម្លៃដូចខាងលើ។ បើចាប់ផ្ដើមដោយគ្មានទិន្នន័យចាស់ សូមរំលងបញ្ជា migrate.py។

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe migrate.py
.\.venv\Scripts\python.exe app.py
~~~

ប្រើសម្រាប់ហាត់លើម៉ាស៊ីនផ្ទាល់ខ្លួន។ គ្មាន Login។ កុំបង្ហោះ .env ឬទិន្នន័យផ្ទាល់ខ្លួនទៅ GitHub។ ចំនួនប្រាក់គិតជា USD និងរក្សាទុកជាសេន។ បើជាលុយរៀល សូមកុំចាត់ទុកលេខ USD ថាជាតម្លៃប្ដូរប្រាក់។

## មេរៀន ៥ ថ្ងៃ

### ១ • Variables, list និង sum

បើក practice.py។ 10000 សេនស្មើ $100។ ចំណាយ 250 និង 1000 សេន សរុប $12.50។ Monthly net គឺចំណូលដកចំណាយក្នុងខែ។ Budget left គឺថវិកាដែលបានកំណត់ដកចំណាយ។ តម្លៃទាំងពីរនេះខុសគ្នា។ សាកបន្ថែម 800 ក្នុងបញ្ជី expenses។ ទាយលទ្ធផលមុនរត់កូដ។

### ២ • Flask និង HTML

បើក templates/index.html រក New entry។ ពេលចុច Save entry ទម្រង់ផ្ញើ POST ទៅ /save។ ក្នុង app.py រក save() និង parse_amount()។ តាមដានតម្លៃ 2.50 ពី form ទៅជា 250 សេន។ សាកបញ្ចូល Income ជា Salary $100 និង Expense ជា Food $2.50 ក្នុងខែតែមួយ។ Monthly net ត្រូវបង្ហាញ $97.50។

### ៣ • PostgreSQL និងការជ្រើសរើសខែ

initialize() បង្កើតតារាង entries និង budgets ដោយស្វ័យប្រវត្តិ។ ក្នុង entries() កូដ to_char(day,'YYYY-MM') យកឆ្នាំនិងខែពីកាលបរិច្ឆេទ។ ប្ដូរខែ រួចចុច View month។ បន្ថែមទិន្នន័យមួយ ហើយត្រឡប់ទៅខែដើម។ ពិនិត្យថា $97.50 នៅដដែល។ បើបញ្ចូលខុស ចុច Edit រួច Save changes។

### ៤ • Dictionary និងរបាយការណ៍

ត្រឡប់ទៅខែដើម។ កំណត់ Set budget $20 និងបន្ថែម Transport $10។ អ្នកគួរឃើញ Monthly net $87.50 និង Left $7.50។ អាន summarize()។ spending.get(name, 0) ផ្ដល់ 0 ពេលជួបប្រភេទចំណាយថ្មី។ បន្ថែម Food $8។ តើ Food សរុបប៉ុន្មាន? តើចំណាយលើសថវិកាប៉ុន្មាន?

### ៥ • CSV និងតេស្ត

ចុច Export CSV រួចបើកក្នុង Excel។ ពិនិត្យថាមានតែប្រតិបត្តិការខែដែលបានជ្រើស។ ក្នុង Terminal ទីពីរ រត់បញ្ជាខាងក្រោម។ តេស្តប្រើ table បណ្ដោះអាសន្ន។

~~~powershell
.\.venv\Scripts\python.exe -m unittest -v
~~~

លំហាត់បន្ថែម សាកបន្ថែមប្រភេទ Internet ទៅ categories ក្នុង app.py។ បញ្ឈប់កម្មវិធី បើកឡើងវិញ ហើយ Refresh។ សាកកត់ត្រាចំណាយ Internet និងពិនិត្យ CSV។

## ចម្លើយ

- ថ្ងៃទី ១ ក្រោយបន្ថែម 800 សេន ចំណូលសុទ្ធ $79.50 និងថវិកានៅសល់ −$0.50។
- ថ្ងៃទី ៤ Food សរុប $10.50 ចំណាយសរុប $20.50 និងលើសថវិកា $0.50។
