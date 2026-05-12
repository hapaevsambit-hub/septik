"""
АКВАБИОСЕП - Краснодар | krdsep.ru
Запуск: python server.py
Туннель для домена: cloudflared tunnel --url http://localhost:8080
"""

import json, time, os, re, secrets
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime
from urllib.parse import urlparse, parse_qs

BIND_IP = "0.0.0.0"
HTTP_PORT = int(os.environ.get("PORT", 5000))
DOMAIN = "krdsep.ru"

ORDERS_DIR = "orders"
PHOTOS_DIR = "photos"
DATA_FILE = "data.json"
LOGO_FILE = "logo.png"
os.makedirs(ORDERS_DIR, exist_ok=True)
os.makedirs(PHOTOS_DIR, exist_ok=True)

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "company_name": "АкваБиоСеп",
        "company_phone": "+7 (928) 037-77-67",
        "company_phone_raw": "+79280377767",
        "company_city": "Краснодар",
        "company_address": "г. Краснодар, ул. Российская, 267",
        "company_email": "info@krdsep.ru",
        "work_hours": "ПН-ПТ: 9:00 – 19:00 | СБ-ВС: выходной",
        "septics": [
            {"id":1,"name":"Топас-С 4","type":"Аэрационный","people":"1-4 человека","volume":"800 л","price":89000,"description":"Станция биологической очистки Топас-С 4 для семьи из 4 человек.","features":["Залповый сброс 175 л","Потребление 1.5 кВт/сут"],"photo":"topas4.jpg"},
            {"id":2,"name":"Топас-С 5","type":"Аэрационный","people":"2-5 человек","volume":"1000 л","price":105000,"description":"Станция Топас-С 5 для семьи из 5 человек.","features":["Залповый сброс 220 л","Потребление 1.5 кВт/сут"],"photo":"topas5.jpg"},
            {"id":3,"name":"Евролос БИО 5","type":"Аэрационный","people":"3-5 человек","volume":"1000 л","price":92000,"description":"Высокая производительность. Корпус из полипропилена 8 мм.","features":["Залповый сброс 200 л","Потребление 1.2 кВт/сут"],"photo":"evrolos5.jpg"},
            {"id":4,"name":"Колодец 5 колец","type":"Накопительный","people":"4-5 человек","volume":"3500 л","price":65000,"description":"Увеличенный накопитель. Больше объём — реже откачка.","features":["Объем 3500 л","5 колец"],"photo":"kolodec5.jpg"},
        ]
    }

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_data():
    return load_data()

def get_septics():
    return get_data()["septics"]

def is_admin(cookie_str):
    return cookie_str and 'aqua_admin=1' in cookie_str
CSS = """
:root{--primary:#0066cc;--primary-dark:#004a99;--primary-light:#e3f2fd;--accent:#2ecc71;--bg:#fff;--bg2:#f8f9fa;--text:#222;--text-light:#666;--border:#e0e0e0;--shadow:0 4px 20px rgba(0,0,0,0.06);--radius:14px}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Segoe UI',Arial,sans-serif;color:var(--text);background:var(--bg);line-height:1.65}
@keyframes fadeUp{from{opacity:0;transform:translateY(30px)}to{opacity:1;transform:translateY(0)}}
.reveal{opacity:0;transform:translateY(30px);transition:all .6s ease}
.reveal.visible{opacity:1;transform:translateY(0)}
.header{background:#fff;box-shadow:0 1px 10px rgba(0,0,0,0.05);position:sticky;top:0;z-index:100}
.header-inner{max-width:1300px;margin:0 auto;padding:10px 20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px}
.logo-img{height:40px;margin-right:10px;vertical-align:middle}
.logo-text{font-size:22px;font-weight:900;display:inline}
.logo-blue{color:#0066cc}
.logo-green{color:#2ecc71}
.logo-sub{font-size:9px;color:var(--text-light);letter-spacing:3px;text-transform:uppercase}
.header-phone{font-size:16px;font-weight:600}
.header-phone a{color:var(--primary);text-decoration:none}
.work-hours-header{font-size:10px;color:var(--text-light)}
.nav{display:flex;gap:18px;list-style:none;flex-wrap:wrap;align-items:center}
.nav a{text-decoration:none;color:var(--text);font-weight:500;font-size:13px;padding:4px 0;border-bottom:2px solid transparent;transition:.3s}
.nav a:hover{color:var(--primary);border-bottom-color:var(--primary)}
.admin-link{background:var(--primary);color:#fff!important;padding:6px 14px!important;border-radius:20px;font-size:12px!important}
.admin-link:hover{background:var(--primary-dark)!important;color:#fff!important;border-bottom:none!important}
.btn{display:inline-block;padding:12px 28px;border-radius:50px;font-weight:700;font-size:14px;text-decoration:none;cursor:pointer;border:none;transition:.3s}
.btn-primary{background:var(--primary);color:#fff}
.btn-primary:hover{background:var(--primary-dark);transform:translateY(-2px)}
.btn-outline{background:transparent;color:var(--primary);border:2px solid var(--primary)}
.btn-outline:hover{background:var(--primary);color:#fff}
.btn-danger{background:#e74c3c;color:#fff}
.btn-danger:hover{background:#c0392b}
.btn-small{padding:6px 15px;font-size:12px}
.section{padding:70px 20px;max-width:1300px;margin:0 auto}
.section-title{font-size:32px;font-weight:900;text-align:center;margin-bottom:10px}
.section-sub{text-align:center;color:var(--text-light);font-size:15px;margin-bottom:40px}
.grid-2{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:22px}
.grid-3{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:22px}
.grid-4{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px}
.card{background:#fff;border-radius:var(--radius);padding:25px;box-shadow:var(--shadow);border:1px solid var(--border);transition:.3s}
.card:hover{transform:translateY(-6px);box-shadow:0 12px 35px rgba(0,0,0,0.1)}
.card-badge{background:var(--accent);color:#fff;padding:3px 12px;border-radius:15px;font-size:11px;font-weight:700;display:inline-block;margin-bottom:5px}
.card-price{font-size:26px;font-weight:900;color:var(--primary);margin:8px 0}
.card-price span{font-size:13px;color:var(--text-light);font-weight:400}
.card-img{width:100%;height:200px;background:var(--bg2);border-radius:10px;display:flex;align-items:center;justify-content:center;margin-bottom:12px;overflow:hidden}
.card-img img{width:100%;height:100%;object-fit:cover}
.card-img-placeholder{font-size:60px;opacity:0.2}
.form-group{margin-bottom:15px}
.form-group label{display:block;font-weight:600;margin-bottom:5px;font-size:13px}
.form-group input,.form-group select,.form-group textarea{width:100%;padding:12px 14px;border:2px solid var(--border);border-radius:10px;font-size:14px;font-family:inherit;transition:.3s}
.form-group input:focus,.form-group select:focus,.form-group textarea:focus{border-color:var(--primary);box-shadow:0 0 0 3px var(--primary-light);outline:none}
.form-row{display:grid;grid-template-columns:1fr 1fr;gap:15px}
.footer{background:#1a1a1a;color:#aaa;padding:40px 20px 20px;margin-top:50px}
.footer-grid{max-width:1300px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:25px}
.footer h4{color:#fff;margin-bottom:10px;font-size:15px}
.footer a{color:#aaa;text-decoration:none;font-size:13px;line-height:2}
.footer a:hover{color:#fff}
.footer-bottom{text-align:center;padding-top:20px;margin-top:20px;border-top:1px solid rgba(255,255,255,0.1);font-size:12px}
.admin-table{width:100%;border-collapse:collapse;margin:15px 0}
.admin-table th{background:var(--primary);color:#fff;padding:10px;font-size:12px;text-align:left}
.admin-table td{padding:8px;border-bottom:1px solid var(--border);font-size:13px}
.admin-table tr:hover{background:var(--bg2)}
@media(max-width:768px){.header-inner{flex-direction:column;text-align:center}.nav{justify-content:center}.form-row{grid-template-columns:1fr}}
"""
def get_logo_html():
    if os.path.exists(LOGO_FILE):
        return '<img src="/logo" class="logo-img" alt="Логотип">'
    return ''

def logo_text_html():
    return '<span class="logo-blue">Аква</span><span class="logo-green">Био</span><span class="logo-blue">Сеп</span>'

def page(title, content, meta="", admin=False):
    data = get_data()
    desc = meta if meta else data["company_name"] + " - установка септиков в " + data["company_city"] + "е. " + data["company_phone"]
    h = '<!DOCTYPE html>\n<html lang="ru">\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n'
    h += '<meta name="description" content="' + desc + '">\n'
    h += '<title>' + title + ' | ' + data["company_name"] + '</title>\n<style>' + CSS + '</style>\n</head>\n<body>\n'
    h += '<header class="header">\n<div class="header-inner">\n'
    h += '<div>' + get_logo_html() + '<span class="logo-text">' + logo_text_html() + '</span><div class="logo-sub">Автономная канализация в ' + data["company_city"] + 'е</div></div>\n'
    h += '<nav><ul class="nav">\n'
    for link, name in [("/","Главная"),("/catalog","Каталог"),("/works","Работы"),("/how","Как работают"),("/calculator","Расчёт"),("/reviews","Отзывы"),("/contacts","Контакты")]:
        h += '<li><a href="' + link + '">' + name + '</a></li>\n'
    if admin:
        h += '<li><a href="/admin/panel" class="admin-link">⚙ Админ</a></li>\n'
    h += '</ul></nav>\n'
    h += '<div style="text-align:right"><div class="header-phone"><a href="tel:' + data["company_phone_raw"] + '">' + data["company_phone"] + '</a></div><div class="work-hours-header">' + data["work_hours"] + '</div></div>\n'
    h += '</div></header>\n'
    h += content + '\n'
    h += '<footer class="footer"><div class="footer-grid">\n'
    h += '<div><h4>' + data["company_name"] + '</h4><p style="font-size:13px">Установка септиков в ' + data["company_city"] + 'е с 2012 г.</p></div>\n'
    h += '<div><h4>Услуги</h4><a href="/catalog">Каталог</a><br><a href="/works">Работы</a><br><a href="/how">Как работают</a><br><a href="/calculator">Расчёт</a></div>\n'
    h += '<div><h4>Контакты</h4><p style="font-size:13px">' + data["company_phone"] + '</p><p style="font-size:13px">' + data["company_email"] + '</p><p style="font-size:13px">' + data["company_address"] + '</p></div>\n'
    h += '</div><div class="footer-bottom">2025 ' + data["company_name"] + '. ' + data["company_city"] + '.</div></footer>\n'
    h += '<script>new IntersectionObserver(function(e){e.forEach(function(x){if(x.isIntersecting)x.target.classList.add("visible")})},{threshold:0.15}).observe(document.querySelectorAll(".reveal"))</script>\n'
    h += '</body></html>'
    return h

def img_or_placeholder(photo_name):
    fpath = os.path.join(PHOTOS_DIR, photo_name)
    if os.path.exists(fpath):
        return '<img src="/photo/' + photo_name + '" alt="" style="width:100%;height:100%;object-fit:cover">'
    return '<div class="card-img-placeholder">🏗️</div>'

def home(admin=False):
    septics = get_septics()
    cards = ""
    for s in septics[:4]:
        cards += '<div class="card reveal"><span class="card-badge">' + s['type'] + '</span>\n'
        cards += '<div class="card-img">' + img_or_placeholder(s.get('photo','')) + '</div>\n'
        cards += '<h3>' + s['name'] + '</h3><p style="color:var(--text-light);font-size:12px">На ' + s['people'] + ' | ' + s['volume'] + '</p>\n'
        cards += '<div class="card-price">' + f"{s['price']:,}" + ' <span>₽</span></div>\n'
        cards += '<a href="/septic/' + str(s['id']) + '" class="btn btn-outline" style="width:100%;text-align:center;margin-top:6px">Подробнее</a></div>\n'
    
    data = get_data()
    h = '<section style="background:linear-gradient(135deg,#004a99,#0066cc,#004a99);padding:90px 20px 60px;text-align:center;color:#fff">\n'
    h += '<h1 style="font-size:38px;font-weight:900">Установка септиков в ' + data["company_city"] + 'е<br>под ключ за 7 дней</h1>\n'
    h += '<p style="font-size:17px;opacity:0.92;margin:15px 0 25px">Бесплатный выезд инженера. Гарантия 5 лет. Рассрочка 0%.</p>\n'
    h += '<a href="/calculator" class="btn btn-primary" style="font-size:16px;padding:14px 35px;background:#2ecc71">Рассчитать стоимость</a>\n'
    h += '<a href="tel:' + data["company_phone_raw"] + '" class="btn btn-outline" style="color:#fff;border-color:#fff;margin-left:10px">' + data["company_phone"] + '</a>\n</section>\n'
    h += '<section class="section"><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:20px;text-align:center">\n'
    for val, label in [("2500+","Установок"),("12","Лет опыта"),("5","Лет гарантии"),("0%","Рассрочка")]:
        h += '<div class="reveal"><div style="font-size:40px;font-weight:900;color:var(--primary)">' + val + '</div><div style="color:var(--text-light);font-size:13px">' + label + '</div></div>\n'
    h += '</div></section>\n'
    h += '<section style="background:var(--bg2);padding:60px 20px"><div class="section" style="padding:0">\n'
    h += '<h2 class="section-title">Популярные модели</h2><p class="section-sub">Топ-4 септика по выбору клиентов</p>\n'
    h += '<div class="grid-4">' + cards + '</div>\n'
    h += '<div style="text-align:center;margin-top:30px"><a href="/catalog" class="btn btn-primary">Смотреть весь каталог</a></div>\n'
    h += '</div></section>\n'
    return h

def catalog():
    septics = get_septics()
    items = ""
    for s in septics:
        items += '<div class="card reveal"><span class="card-badge">' + s['type'] + '</span>\n'
        items += '<div class="card-img">' + img_or_placeholder(s.get('photo','')) + '</div>\n'
        items += '<h3>' + s['name'] + '</h3><p style="font-size:12px;color:var(--text-light)">На ' + s['people'] + ' | ' + s['volume'] + '</p>\n'
        items += '<div class="card-price">' + f"{s['price']:,}" + ' <span>₽</span></div>\n'
        items += '<a href="/septic/' + str(s['id']) + '" class="btn btn-outline" style="width:100%;text-align:center">Подробнее</a></div>\n'
    return '<section style="padding:100px 20px 40px"><div class="section"><h1 class="section-title">Каталог септиков</h1><p class="section-sub">Сертифицированное оборудование с гарантией</p><div class="grid-2">' + items + '</div></div></section>'
def septic_detail(sid):
    septics = get_septics()
    s = next((x for x in septics if x['id']==sid), None)
    if not s: return '<section style="padding:150px;text-align:center"><h1>Не найдено</h1></section>'
    feats = "".join(['<li>' + f + '</li>' for f in s.get('features',[])])
    img_html = img_or_placeholder(s.get('photo','')).replace('card-img','').replace('height:200px','max-height:400px')
    return '<section style="padding:100px 20px 40px"><div class="section"><div class="grid-2" style="align-items:start"><div>' + img_html + '</div><div><span class="card-badge">' + s['type'] + '</span>\n<h1 style="font-size:30px;font-weight:900;margin:10px 0">' + s['name'] + '</h1>\n<div style="font-size:32px;font-weight:900;color:var(--primary)">' + f"{s['price']:,}" + ' <span style="font-size:16px;color:var(--text-light)">₽</span></div>\n<p style="margin:12px 0;line-height:1.7">' + s.get('description','') + '</p>\n<div style="background:var(--bg2);padding:18px;border-radius:var(--radius)"><h4>Характеристики:</h4><ul style="padding-left:18px">' + feats + '</ul></div>\n<a href="/calculator" class="btn btn-primary" style="width:100%;text-align:center;margin-top:15px">Заказать ' + s['name'] + '</a></div></div></div></section>'

def how_page():
    return '<section style="padding:100px 20px 40px"><div class="section"><h1 class="section-title">Как работают септики</h1><div style="max-width:850px;margin:0 auto;font-size:15px;line-height:1.8"><h2 style="color:var(--primary)">Что такое септик?</h2><p>Септик — автономная система очистки сточных вод. Станции (Топас, Тверь, Евролос) очищают воду на 95-98%.</p><h2 style="color:var(--primary);margin-top:30px">Этапы очистки</h2><div class="grid-2" style="margin:20px 0">'+''.join(['<div class="card"><h3 style="color:var(--primary)">'+t+'</h3><p>'+d+'</p></div>' for t,d in [("1. Механическая","Крупные частицы оседают на дно."),("2. Биологическая","Бактерии перерабатывают органику."),("3. Фильтрация","Вода проходит фильтр."),("4. Отвод","Чистая вода уходит в дренаж.")]])+'</div></div></div></section>'

def works():
    data = [("Топас-С 5","пос. Знаменский","Март 2025"),("Евролос БИО 5","Гидростроителей","Февраль 2025"),("Колодец 5 колец","Елизаветинская","Январь 2025")]
    items = "".join(['<div class="card reveal"><div style="background:var(--bg2);height:200px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:60px;opacity:0.2;margin-bottom:12px">🏗️</div><h3>'+t+'</h3><p style="color:var(--text-light);font-size:13px">📍 '+l+'</p><p style="font-size:12px">📅 '+d+'</p></div>' for t,l,d in data])
    return '<section style="padding:100px 20px 40px"><div class="section"><h1 class="section-title">Наши работы</h1><div class="grid-2">'+items+'</div></div></section>'

def calculator():
    septics = get_septics()
    opts = "".join(['<option value="'+str(s['id'])+'">'+s['name']+'</option>' for s in septics])
    prices = json.dumps({s['id']: s['price'] for s in septics})
    return '<section style="padding:100px 20px 40px"><div class="section"><h1 class="section-title">Расчёт стоимости</h1><div style="max-width:600px;margin:0 auto;background:#fff;padding:30px;border-radius:var(--radius);box-shadow:var(--shadow)"><div class="form-group"><label>Тип септика</label><select id="type"><option value="">Выберите...</option>'+opts+'</select></div><div class="form-group"><label>Проживающих</label><select id="people"><option value="">Выберите...</option><option value="2">1-2</option><option value="4">3-4</option><option value="6">5-6</option><option value="8">7-8</option></select></div><div class="form-group"><label>Грунт</label><select id="soil"><option value="">Выберите...</option><option value="0.8">Песок</option><option value="1.0">Суглинок</option><option value="1.3">Глина</option></select></div><div class="form-group"><label>Имя</label><input type="text" id="name" placeholder="Ваше имя"></div><div class="form-group"><label>Телефон</label><input type="tel" id="phone" placeholder="+7 (900) 000-00-00"></div><div id="result" style="display:none;background:var(--primary-light);padding:20px;border-radius:var(--radius);text-align:center;margin:15px 0"><div style="font-size:38px;font-weight:900;color:var(--primary)" id="price">0 <span style="font-size:14px">₽</span></div></div><button class="btn btn-primary" style="width:100%;padding:14px" onclick="calc()">Рассчитать</button></div></div></section><script>function calc(){var t=document.getElementById("type").value,p=document.getElementById("people").value,s=document.getElementById("soil").value,n=document.getElementById("name").value,ph=document.getElementById("phone").value;if(!t||!p||!s||!n||!ph){alert("Заполните все поля");return}var bp='+prices+'[parseInt(t)]||50000;var total=Math.round(bp*parseInt(p)/4*parseFloat(s));document.getElementById("result").style.display="block";document.getElementById("price").innerHTML=total.toLocaleString()+" <span>₽</span>";fetch("/order",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({type:t,name:n,phone:ph,price:total,time:new Date().toString()})})}</script>'

def reviews():
    revs = [("Александр К.","Отличная работа!"),("Елена В.","Всё быстро и чисто."),("Сергей М.","Советую всем.")]
    items = "".join(['<div class="card reveal"><div style="color:#f39c12;font-size:16px">★★★★★</div><p style="font-style:italic;margin:10px 0">«'+t+'»</p><b>'+n+'</b></div>' for n,t in revs])
    return '<section style="padding:100px 20px 40px"><div class="section"><h1 class="section-title">Отзывы</h1><div class="grid-2">'+items+'</div></div></section>'

def contacts():
    data = get_data()
    items = ''.join(['<div class="card" style="text-align:center"><div style="font-size:40px">'+i+'</div><h3>'+t+'</h3><p>'+d+'</p></div>' for i,t,d in [
        ("📞","Телефон",'<a href="tel:'+data["company_phone_raw"]+'">'+data["company_phone"]+'</a><br><span style="font-size:13px;color:var(--text-light)">'+data["work_hours"]+'</span>'),
        ("📍","Адрес",data["company_address"]),
        ("📧","Email",data["company_email"]),
        ("🕐","Режим",data["work_hours"])
    ]])
    return '<section style="padding:100px 20px 40px"><div class="section"><h1 class="section-title">Контакты</h1><div class="grid-2">'+items+'</div></div></section>'

def admin_page():
    data = get_data()
    septics = get_septics()
    orders = len([f for f in os.listdir(ORDERS_DIR) if f.endswith('.json')])
    
    septic_rows = ""
    for s in septics:
        septic_rows += '<tr><td>'+str(s['id'])+'</td><td>'+s['name']+'</td><td>'+s['type']+'</td><td>'+f"{s['price']:,}₽"+'</td><td><a href="/admin/delete/'+str(s['id'])+'" class="btn btn-danger btn-small" onclick="return confirm(\'Удалить?\')">Удалить</a></td></tr>\n'
    
    html = '<section style="padding:100px 20px 40px"><div class="section">'
    html += '<h1 class="section-title">Админ-панель</h1>'
    html += '<p style="text-align:center"><a href="/admin/logout" style="color:red">Выйти из админки</a></p>'
    
    html += '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin:25px 0">'
    html += '<div class="card" style="text-align:center"><div style="font-size:42px;font-weight:900;color:var(--primary)">'+str(orders)+'</div><p>Заказов</p></div>'
    html += '<div class="card" style="text-align:center"><div style="font-size:42px;font-weight:900;color:var(--primary)">'+str(len(septics))+'</div><p>Септиков</p></div>'
    html += '<div class="card" style="text-align:center"><div style="font-size:16px;color:var(--primary);margin-top:10px">'+('Загружен' if os.path.exists(LOGO_FILE) else 'Нет')+'</div><p>Логотип</p></div>'
    html += '</div>'
    html += '<a href="/admin/orders" class="btn btn-primary">📋 Заказы</a> <a href="/" class="btn btn-outline">← На сайт</a>'
    
    html += '<hr style="margin:25px 0;border-color:var(--border)"><h3>🏢 Настройки компании</h3>'
    html += '<form action="/admin/settings" method="post"><div class="form-row"><div class="form-group"><label>Название</label><input type="text" name="company_name" value="'+data["company_name"]+'"></div><div class="form-group"><label>Телефон</label><input type="text" name="company_phone" value="'+data["company_phone"]+'"></div></div>'
    html += '<div class="form-row"><div class="form-group"><label>Город</label><input type="text" name="company_city" value="'+data["company_city"]+'"></div><div class="form-group"><label>Адрес</label><input type="text" name="company_address" value="'+data["company_address"]+'"></div></div>'
    html += '<div class="form-row"><div class="form-group"><label>Email</label><input type="text" name="company_email" value="'+data["company_email"]+'"></div><div class="form-group"><label>Режим работы</label><input type="text" name="work_hours" value="'+data["work_hours"]+'"></div></div>'
    html += '<button type="submit" class="btn btn-primary">Сохранить</button></form>'
    
    html += '<hr style="margin:25px 0;border-color:var(--border)"><h3>🖼️ Логотип</h3>'
    if os.path.exists(LOGO_FILE):
        html += '<p><img src="/logo" style="max-height:50px"></p>'
    html += '<form action="/admin/upload_logo" method="post" enctype="multipart/form-data"><div class="form-group"><label>PNG файл</label><input type="file" name="logo" accept="image/png"></div><button type="submit" class="btn btn-primary">Загрузить</button></form>'
    
    html += '<hr style="margin:25px 0;border-color:var(--border)"><h3>📋 Каталог</h3>'
    html += '<table class="admin-table"><tr><th>ID</th><th>Название</th><th>Тип</th><th>Цена</th><th>Действие</th></tr>'+septic_rows+'</table>'
    
    html += '<hr style="margin:25px 0;border-color:var(--border)"><h3>➕ Добавить септик</h3>'
    html += '<form action="/admin/add_septic" method="post"><div class="form-row"><div class="form-group"><label>Название</label><input type="text" name="name" required></div><div class="form-group"><label>Тип</label><select name="type"><option>Аэрационный</option><option>Накопительный</option><option>Энергонезависимый</option></select></div></div>'
    html += '<div class="form-row"><div class="form-group"><label>Человек</label><input type="text" name="people" required></div><div class="form-group"><label>Объём</label><input type="text" name="volume" required></div></div>'
    html += '<div class="form-row"><div class="form-group"><label>Цена</label><input type="number" name="price" required></div><div class="form-group"><label>Фото</label><input type="text" name="photo"></div></div>'
    html += '<div class="form-group"><label>Описание</label><textarea name="description" rows="2"></textarea></div>'
    html += '<div class="form-group"><label>Характеристики (через запятую)</label><input type="text" name="features"></div>'
    html += '<button type="submit" class="btn btn-primary">Добавить</button></form>'
    
    html += '<hr style="margin:25px 0;border-color:var(--border)"><h3>📸 Загрузить фото</h3>'
    html += '<form action="/upload" method="post" enctype="multipart/form-data"><div class="form-row"><div class="form-group"><label>Файл</label><input type="file" name="photo" accept="image/*"></div><div class="form-group"><label>Имя файла</label><input type="text" name="filename" placeholder="topas4.jpg"></div></div><button type="submit" class="btn btn-primary">Загрузить</button></form>'
    
    html += '</div></section>'
    return html
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path.rstrip('/') or '/'
        cookie = self.headers.get('Cookie', '')
        admin = is_admin(cookie)
        
        routes = {
            '/':('Главная',home),'/catalog':('Каталог',catalog),'/how':('Как работают',how_page),
            '/works':('Наши работы',works),'/calculator':('Расчёт',calculator),
            '/reviews':('Отзывы',reviews),'/contacts':('Контакты',contacts),
        }
        
        if path in routes:
            title, func = routes[path]
            self._html(page(title, func(), admin=admin))
        
        elif path == '/admin':
            self.send_response(302)
            self.send_header('Set-Cookie', 'aqua_admin=1; Path=/; Max-Age=31536000; HttpOnly')
            self.send_header('Location', '/admin/panel')
            self.end_headers()
        
        elif path == '/admin/panel':
            if not admin:
                self.send_response(302)
                self.send_header('Set-Cookie', 'aqua_admin=1; Path=/; Max-Age=31536000; HttpOnly')
                self.send_header('Location', '/admin/panel')
                self.end_headers()
                return
            self._html(page('Админ-панель', admin_page(), admin=True))
        
        elif path == '/admin/logout':
            self.send_response(302)
            self.send_header('Set-Cookie', 'aqua_admin=0; Path=/; Max-Age=1')
            self.send_header('Location', '/')
            self.end_headers()
        
        elif path.startswith('/admin/delete/'):
            if not admin:
                self._redirect('/admin')
                return
            try:
                sid = int(path.split('/')[-1])
                data = get_data()
                data['septics'] = [s for s in data['septics'] if s['id'] != sid]
                save_data(data)
            except: pass
            self._redirect('/admin/panel')
        
        elif path.startswith('/septic/'):
            try:
                sid = int(path.split('/')[-1])
                septics = get_septics()
                s = next((x for x in septics if x['id']==sid), None)
                self._html(page(s['name'] if s else 'Септик', septic_detail(sid), admin=admin))
            except: self._404()
        
        elif path.startswith('/photo/'):
            fpath = os.path.join(PHOTOS_DIR, path.split('/')[-1])
            if os.path.exists(fpath):
                self._serve_file(fpath)
            else: self._404()
        
        elif path == '/logo':
            if os.path.exists(LOGO_FILE):
                self._serve_file(LOGO_FILE, 'image/png')
            else: self._404()
        
        elif path == '/admin/orders':
            if not admin:
                self._redirect('/admin')
                return
            h = '<html><head><meta charset=utf-8><title>Заказы</title><style>body{font-family:Arial;padding:30px;background:#f5f5f5}table{width:100%;border-collapse:collapse;background:#fff;border-radius:10px}th{background:#0066cc;color:#fff;padding:12px}td{padding:10px;border-bottom:1px solid #eee}</style></head><body><h1>📋 Заказы</h1><a href="/admin/panel">← Админка</a><table><tr><th>#</th><th>Дата</th><th>Имя</th><th>Телефон</th><th>Сумма</th></tr>'
            for i,f in enumerate(sorted(os.listdir(ORDERS_DIR),reverse=True)):
                with open(os.path.join(ORDERS_DIR,f)) as fh: d=json.load(fh)
                septics = get_septics()
                s=next((x for x in septics if x['id']==int(d.get('type',0))),None)
                h+=f'<tr><td>{i+1}</td><td>{d.get("time","?")[:16]}</td><td><b>{d.get("name","?")}</b></td><td>{d.get("phone","?")}</td><td>{d.get("price",0):,}₽ ({s["name"] if s else "?"})</td></tr>'
            h+='</table></body></html>'
            self._html(h)
        else: self._404()
    
    def do_POST(self):
        cl = int(self.headers.get('Content-Length',0))
        raw = self.rfile.read(cl) if cl>0 else b''
        
        if self.path == '/order':
            data = json.loads(raw)
            ts = datetime.now().strftime('%Y%m%d_%H%M%S')
            with open(f'{ORDERS_DIR}/order_{ts}.json','w',encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"📋 ЗАКАЗ: {data.get('name')} | {data.get('price',0):,}₽")
            self._json({'ok':1})
        
        elif self.path == '/admin/settings':
            data = parse_qs(raw.decode('utf-8'))
            cur = get_data()
            cur['company_name'] = data.get('company_name',[cur['company_name']])[0]
            cur['company_phone'] = data.get('company_phone',[cur['company_phone']])[0]
            cur['company_phone_raw'] = cur['company_phone'].replace(' ','').replace('-','')
            cur['company_city'] = data.get('company_city',[cur['company_city']])[0]
            cur['company_address'] = data.get('company_address',[cur['company_address']])[0]
            cur['company_email'] = data.get('company_email',[cur['company_email']])[0]
            cur['work_hours'] = data.get('work_hours',[cur['work_hours']])[0]
            save_data(cur)
            self._redirect('/admin/panel')
        
        elif self.path == '/admin/add_septic':
            data = parse_qs(raw.decode('utf-8'))
            cur = get_data()
            nid = max([s['id'] for s in cur['septics']]+[0])+1
            cur['septics'].append({
                'id':nid,'name':data.get('name',[''])[0],'type':data.get('type',[''])[0],
                'people':data.get('people',[''])[0],'volume':data.get('volume',[''])[0],
                'price':int(data.get('price',['0'])[0]),'description':data.get('description',[''])[0],
                'features':[f.strip() for f in data.get('features',[''])[0].split(',') if f.strip()],
                'photo':data.get('photo',[''])[0]
            })
            save_data(cur)
            self._redirect('/admin/panel')
        
        elif self.path in ['/admin/upload_logo','/upload']:
            try:
                ct = self.headers.get('Content-Type','')
                if 'multipart' in ct:
                    boundary = ct.split('boundary=')[1].encode()
                    for part in raw.split(b'--'+boundary):
                        if b'filename=' in part:
                            h_end = part.find(b'\r\n\r\n')
                            body = part[h_end+4:-2]
                            fm = re.search(r'filename="(.+?)"', part[:h_end].decode())
                            fname = fm.group(1) if fm else 'upload.jpg'
                            fpath = LOGO_FILE if self.path == '/admin/upload_logo' else os.path.join(PHOTOS_DIR, fname)
                            with open(fpath,'wb') as f: f.write(body)
            except: pass
            self._redirect('/admin/panel')
        
        else: self._json({'ok':1})
    
    def _html(self, h):
        try:
            self.send_response(200);self.send_header('Content-type','text/html; charset=utf-8');self.end_headers();self.wfile.write(h.encode())
        except: pass
    
    def _json(self, d):
        self.send_response(200);self.send_header('Content-type','application/json');self.end_headers();self.wfile.write(json.dumps(d).encode())
    
    def _redirect(self, loc):
        self.send_response(302);self.send_header('Location',loc);self.end_headers()
    
    def _serve_file(self, fpath, ct=None):
        if not ct: ct = 'image/jpeg' if fpath.endswith('.jpg') else 'image/png'
        self.send_response(200);self.send_header('Content-type',ct);self.end_headers()
        with open(fpath,'rb') as f: self.wfile.write(f.read())
    
    def _404(self):
        self._html(page('404','<section style="padding:150px;text-align:center"><h1>404</h1><a href="/">На главную</a></section>'))
    
    def log_message(self,*a): pass

if __name__=="__main__":
    d = get_data()
    print(f"""
╔══════════════════════════════════════════╗
║  {d['company_name']} | {d['company_city']}             ║
║  {d['company_phone']}                      ║
╠══════════════════════════════════════════╣
║  Сайт:    http://localhost:{HTTP_PORT}          ║
║  Админ:   /admin                        ║
║  Домен:   {DOMAIN}                    ║
╠══════════════════════════════════════════╣
║  Для домена выполни в терминале:        ║
║  cloudflared tunnel --url http://localhost:{HTTP_PORT} ║
╚══════════════════════════════════════════╝
""")
    HTTPServer((BIND_IP,HTTP_PORT),Handler).serve_forever()