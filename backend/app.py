import sqlite3
import json
import time
import random
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, g
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DATABASE = 'pet_game.db'

PET_TYPES = {
    'dinosaur': {'name': '小恐龙', 'emoji': '🦖', 'colors': ['绿色', '蓝色', '紫色']},
    'cat': {'name': '小猫咪', 'emoji': '🐱', 'colors': ['橘色', '黑色', '白色']},
    'dog': {'name': '小狗狗', 'emoji': '🐶', 'colors': ['黄色', '棕色', '黑白']},
    'dragon': {'name': '小火龙', 'emoji': '🔥', 'colors': ['红色', '橙色', '金色']},
    'penguin': {'name': '小企鹅', 'emoji': '🐧', 'colors': ['黑白', '蓝色', '粉色']}
}

ITEMS = {
    'food_normal': {'name': '普通食物', 'price': 10, 'effect': {'hunger': 20, 'happiness': 5}},
    'food_canned': {'name': '高级罐头', 'price': 30, 'effect': {'hunger': 40, 'happiness': 10}},
    'shampoo': {'name': '沐浴露', 'price': 15, 'effect': {'cleanliness': 30, 'happiness': 5}},
    'toy_ball': {'name': '玩具球', 'price': 20, 'effect': {'happiness': 25, 'energy': -10}},
    'medicine': {'name': '万能药', 'price': 50, 'effect': {'health': 30}},
    'candy': {'name': '彩虹糖', 'price': 25, 'effect': {'happiness': 50, 'health': -5}}
}

BACKGROUNDS = [
    {'id': 'forest', 'name': '森林', 'price': 100, 'color': '#228B22'},
    {'id': 'ocean', 'name': '海洋', 'price': 150, 'color': '#1E90FF'},
    {'id': 'starry', 'name': '星空', 'price': 200, 'color': '#191970'},
    {'id': 'cozy', 'name': '温馨小屋', 'price': 120, 'color': '#DEB887'}
]

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

DAILY_TASKS = [
    {'id': 'feed_3', 'name': '喂养宠物3次', 'desc': '喂养任意宠物3次', 'type': 'daily', 'target': 3, 'reward_coins': 30, 'reward_item': None},
    {'id': 'clean_2', 'name': '清洁宠物2次', 'desc': '清洁任意宠物2次', 'type': 'daily', 'target': 2, 'reward_coins': 25, 'reward_item': None},
    {'id': 'play_2', 'name': '玩耍2次', 'desc': '和任意宠物玩耍2次', 'type': 'daily', 'target': 2, 'reward_coins': 25, 'reward_item': None},
    {'id': 'checkin', 'name': '每日签到', 'desc': '完成每日签到', 'type': 'daily', 'target': 1, 'reward_coins': 20, 'reward_item': None},
    {'id': 'feed_streak_3', 'name': '连续喂养', 'desc': '连续3天每天至少喂养1次', 'type': 'streak', 'target': 3, 'reward_coins': 50, 'reward_item': 'food_canned'},
    {'id': 'play_game', 'name': '玩小游戏', 'desc': '完成一次小游戏', 'type': 'daily', 'target': 1, 'reward_coins': 20, 'reward_item': None},
]

EXPLORATION_PLACES = [
    {'id': 'forest', 'name': '神秘森林', 'emoji': '🌲', 'duration': 10, 'min_level': 1, 'coin_reward': (10, 30), 'item_chance': 0.4},
    {'id': 'mountain', 'name': '高山秘境', 'emoji': '⛰️', 'duration': 20, 'min_level': 3, 'coin_reward': (20, 50), 'item_chance': 0.5},
    {'id': 'beach', 'name': '阳光海滩', 'emoji': '🏖️', 'duration': 15, 'min_level': 2, 'coin_reward': (15, 40), 'item_chance': 0.45},
    {'id': 'cave', 'name': '幽暗洞穴', 'emoji': '🕳️', 'duration': 30, 'min_level': 5, 'coin_reward': (40, 80), 'item_chance': 0.6},
]

EXPLORATION_ITEMS = ['food_normal', 'food_canned', 'shampoo', 'toy_ball', 'medicine', 'candy']

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS player (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            coins INTEGER DEFAULT 100,
            last_checkin TEXT,
            feed_streak INTEGER DEFAULT 0,
            last_feed_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            color TEXT NOT NULL,
            stage TEXT DEFAULT 'egg',
            age INTEGER DEFAULT 0,
            hunger INTEGER DEFAULT 100,
            cleanliness INTEGER DEFAULT 100,
            happiness INTEGER DEFAULT 100,
            energy INTEGER DEFAULT 100,
            health INTEGER DEFAULT 100,
            is_sleeping INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 0,
            is_stored INTEGER DEFAULT 0,
            is_exploring INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            last_updated TEXT DEFAULT CURRENT_TIMESTAMP,
            evolution_stage INTEGER DEFAULT 0
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id TEXT NOT NULL,
            name TEXT NOT NULL,
            desc TEXT NOT NULL,
            type TEXT NOT NULL,
            target INTEGER NOT NULL,
            progress INTEGER DEFAULT 0,
            reward_coins INTEGER DEFAULT 0,
            reward_item TEXT,
            status TEXT DEFAULT 'active',
            date TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS explorations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pet_ids TEXT NOT NULL,
            place_id TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            status TEXT DEFAULT 'ongoing',
            reward_coins INTEGER DEFAULT 0,
            reward_items TEXT DEFAULT '[]',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS stored_pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pet_id INTEGER NOT NULL,
            stored_at TEXT DEFAULT CURRENT_TIMESTAMP
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT NOT NULL,
            quantity INTEGER DEFAULT 0
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS diary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pet_id INTEGER,
            event_type TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS room_decor (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            background TEXT DEFAULT 'forest',
            furniture TEXT DEFAULT '{}',
            decorations TEXT DEFAULT '[]',
            owned_backgrounds TEXT DEFAULT '["forest"]'
        )''')
        
        cursor.execute('SELECT COUNT(*) FROM player')
        if cursor.fetchone()[0] == 0:
            cursor.execute('INSERT INTO player (coins) VALUES (100)')
            cursor.execute('INSERT INTO room_decor DEFAULT VALUES')
        
        db.commit()

def calculate_offline_stats(pet):
    now = datetime.now()
    last_updated = datetime.strptime(pet['last_updated'], '%Y-%m-%d %H:%M:%S')
    hours_passed = (now - last_updated).total_seconds() / 3600
    
    if hours_passed < 0.01:
        return dict(pet)
    
    updated = dict(pet)
    
    hunger_decay = 5 * hours_passed
    cleanliness_decay = 3 * hours_passed
    happiness_decay = 2 * hours_passed
    energy_decay = 4 * hours_passed
    
    if pet['is_sleeping']:
        energy_gain = 15 * hours_passed
        updated['energy'] = min(100, updated['energy'] + energy_gain)
        if updated['energy'] >= 100:
            updated['is_sleeping'] = 0
    else:
        updated['energy'] = max(0, updated['energy'] - energy_decay)
    
    updated['hunger'] = max(0, updated['hunger'] - hunger_decay)
    updated['cleanliness'] = max(0, updated['cleanliness'] - cleanliness_decay)
    updated['happiness'] = max(0, updated['happiness'] - happiness_decay)
    
    if updated['hunger'] < 20 or updated['cleanliness'] < 20 or updated['happiness'] < 20:
        updated['health'] = max(0, updated['health'] - 2 * hours_passed)
    
    days_passed = hours_passed / 24
    updated['age'] += days_passed
    
    updated['last_updated'] = now.strftime('%Y-%m-%d %H:%M:%S')
    
    return updated

def update_pet_stage(pet):
    age = pet['age']
    current_stage = pet['stage']
    new_stage = current_stage
    
    if age >= 30 and current_stage != 'adult':
        new_stage = 'adult'
    elif age >= 7 and current_stage not in ['adult', 'teen']:
        new_stage = 'teen'
    elif age >= 1 and current_stage not in ['adult', 'teen', 'child']:
        new_stage = 'child'
    
    if new_stage != current_stage:
        pet['stage'] = new_stage
        add_diary_entry(pet['id'], 'evolution', f'{pet["name"]} 成长到了 {get_stage_name(new_stage)}！')
    
    return pet

def get_stage_name(stage):
    names = {
        'egg': '蛋期',
        'child': '幼年期',
        'teen': '成长期',
        'adult': '成年期'
    }
    return names.get(stage, stage)

def get_pet_emoji(pet):
    pet_type = pet['type']
    stage = pet['stage']
    base = PET_TYPES[pet_type]['emoji']
    
    if stage == 'egg':
        return '🥚'
    elif stage == 'child':
        return base
    elif stage == 'teen':
        return base
    else:
        return base

def get_pet_mood(pet):
    if pet['stage'] == 'egg':
        return {'emoji': '🥚', 'text': '孵化中'}
    if pet['health'] < 50:
        return {'emoji': '🤒', 'text': '生病'}
    elif pet['hunger'] < 30:
        return {'emoji': '🍽️', 'text': '饿了'}
    elif pet['energy'] < 20:
        return {'emoji': '😴', 'text': '困了'}
    elif pet['cleanliness'] < 30:
        return {'emoji': '💩', 'text': '脏了'}
    elif pet['happiness'] < 30:
        return {'emoji': '😢', 'text': '伤心'}
    else:
        return {'emoji': '😊', 'text': '开心'}

def add_diary_entry(pet_id, event_type, message, db=None):
    if db is None:
        with app.app_context():
            db = get_db()
            db.execute('INSERT INTO diary (pet_id, event_type, message) VALUES (?, ?, ?)',
                       (pet_id, event_type, message))
            db.commit()
    else:
        db.execute('INSERT INTO diary (pet_id, event_type, message) VALUES (?, ?, ?)',
                   (pet_id, event_type, message))

def save_pet(pet, db=None):
    if db is None:
        db = get_db()
        db.execute('''UPDATE pets SET 
            name=?, type=?, color=?, stage=?, age=?, hunger=?, cleanliness=?, 
            happiness=?, energy=?, health=?, is_sleeping=?, is_active=?, 
            is_stored=?, is_exploring=?, last_updated=?, evolution_stage=? WHERE id=?''',
            (pet['name'], pet['type'], pet['color'], pet['stage'], pet['age'],
             pet['hunger'], pet['cleanliness'], pet['happiness'], pet['energy'],
             pet['health'], pet['is_sleeping'], pet['is_active'],
             pet.get('is_stored', 0), pet.get('is_exploring', 0),
             pet['last_updated'], pet['evolution_stage'], pet['id']))
        db.commit()
    else:
        db.execute('''UPDATE pets SET 
            name=?, type=?, color=?, stage=?, age=?, hunger=?, cleanliness=?, 
            happiness=?, energy=?, health=?, is_sleeping=?, is_active=?, 
            is_stored=?, is_exploring=?, last_updated=?, evolution_stage=? WHERE id=?''',
            (pet['name'], pet['type'], pet['color'], pet['stage'], pet['age'],
             pet['hunger'], pet['cleanliness'], pet['happiness'], pet['energy'],
             pet['health'], pet['is_sleeping'], pet['is_active'],
             pet.get('is_stored', 0), pet.get('is_exploring', 0),
             pet['last_updated'], pet['evolution_stage'], pet['id']))

@app.route('/api/player', methods=['GET'])
def get_player():
    db = get_db()
    player = db.execute('SELECT * FROM player LIMIT 1').fetchone()
    return jsonify(dict(player))

@app.route('/api/pets', methods=['GET'])
def get_pets():
    db = get_db()
    pets = db.execute('SELECT * FROM pets WHERE is_stored = 0').fetchall()
    result = []
    for pet in pets:
        pet_dict = calculate_offline_stats(dict(pet))
        pet_dict = update_pet_stage(pet_dict)
        save_pet(pet_dict)
        pet_dict['emoji'] = get_pet_emoji(pet_dict)
        pet_dict['mood'] = get_pet_mood(pet_dict)
        pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
        result.append(pet_dict)
    return jsonify(result)

@app.route('/api/pets/active', methods=['GET'])
def get_active_pet():
    db = get_db()
    pet = db.execute('SELECT * FROM pets WHERE is_active = 1 LIMIT 1').fetchone()
    if pet:
        pet_dict = calculate_offline_stats(dict(pet))
        pet_dict = update_pet_stage(pet_dict)
        save_pet(pet_dict)
        pet_dict['emoji'] = get_pet_emoji(pet_dict)
        pet_dict['mood'] = get_pet_mood(pet_dict)
        pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
        return jsonify(pet_dict)
    return jsonify(None)

@app.route('/api/pets', methods=['POST'])
def create_pet():
    data = request.json
    db = get_db()
    
    count = db.execute('SELECT COUNT(*) FROM pets').fetchone()[0]
    if count >= 3:
        return jsonify({'error': '最多只能拥有3只宠物'}), 400
    
    pet_type = data.get('type')
    name = data.get('name', '我的宠物')
    color = data.get('color', PET_TYPES[pet_type]['colors'][0])
    
    if pet_type not in PET_TYPES:
        return jsonify({'error': '无效的宠物类型'}), 400
    
    if count == 0:
        is_active = 1
    else:
        is_active = 0
    
    cursor = db.execute('''INSERT INTO pets (name, type, color, is_active)
                          VALUES (?, ?, ?, ?)''', (name, pet_type, color, is_active))
    pet_id = cursor.lastrowid
    db.commit()
    
    add_diary_entry(pet_id, 'birth', f'{name} 出生了！')
    
    return jsonify({'success': True, 'pet_id': pet_id})

@app.route('/api/pets/<int:pet_id>/activate', methods=['POST'])
def activate_pet(pet_id):
    db = get_db()
    db.execute('UPDATE pets SET is_active = 0')
    db.execute('UPDATE pets SET is_active = 1 WHERE id = ?', (pet_id,))
    db.commit()
    return jsonify({'success': True})

@app.route('/api/pets/<int:pet_id>/feed', methods=['POST'])
def feed_pet(pet_id):
    data = request.json
    item_id = data.get('item_id', 'food_normal')
    
    if item_id not in ITEMS:
        return jsonify({'error': '无效的物品'}), 400
    
    item = ITEMS[item_id]
    
    db = get_db()
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    if not pet:
        return jsonify({'error': '宠物不存在'}), 404
    
    pet_dict = calculate_offline_stats(dict(pet))
    
    if pet_dict['stage'] == 'egg':
        return jsonify({'error': '宠物还在蛋里，耐心等待孵化吧！'}), 400
    
    if item_id == 'medicine' and pet_dict['health'] >= 100:
        return jsonify({'error': '宠物很健康，不需要吃药'}), 400
    
    effect = item['effect']
    for stat, value in effect.items():
        if stat in pet_dict:
            pet_dict[stat] = max(0, min(100, pet_dict[stat] + value))
    
    pet_dict['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    save_pet(pet_dict)
    
    messages = {
        'food_normal': f'{pet_dict["name"]} 吃得很开心！',
        'food_canned': f'{pet_dict["name"]} 很喜欢这个罐头！',
        'medicine': f'{pet_dict["name"]} 感觉好多了！'
    }
    add_diary_entry(pet_id, 'feed', messages.get(item_id, f'{pet_dict["name"]} 吃东西了！'))
    
    update_task_progress('feed')
    
    today = datetime.now().strftime('%Y-%m-%d')
    player = db.execute('SELECT * FROM player LIMIT 1').fetchone()
    if player['last_feed_date'] != today:
        new_streak = (player['feed_streak'] or 0) + 1
        db.execute('UPDATE player SET feed_streak = ?, last_feed_date = ?', (new_streak, today))
        
        streak_task = db.execute('SELECT * FROM tasks WHERE task_id = ? AND date = ?',
                                ('feed_streak_3', today)).fetchone()
        if streak_task and streak_task['status'] == 'active':
            new_progress = min(new_streak, streak_task['target'])
            status = 'completed' if new_progress >= streak_task['target'] else 'active'
            db.execute('UPDATE tasks SET progress = ?, status = ? WHERE id = ?',
                      (new_progress, status, streak_task['id']))
        db.commit()
    
    pet_dict['emoji'] = get_pet_emoji(pet_dict)
    pet_dict['mood'] = get_pet_mood(pet_dict)
    pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
    
    return jsonify(pet_dict)

@app.route('/api/pets/<int:pet_id>/clean', methods=['POST'])
def clean_pet(pet_id):
    data = request.json
    action = data.get('action', 'bath')
    
    db = get_db()
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    if not pet:
        return jsonify({'error': '宠物不存在'}), 404
    
    pet_dict = calculate_offline_stats(dict(pet))
    
    if pet_dict['stage'] == 'egg':
        return jsonify({'error': '宠物还在蛋里，耐心等待孵化吧！'}), 400
    
    if action == 'bath':
        pet_dict['cleanliness'] = min(100, pet_dict['cleanliness'] + 30)
        pet_dict['happiness'] = min(100, pet_dict['happiness'] + 10)
        msg = f'{pet_dict["name"]} 洗得干干净净！'
    else:
        pet_dict['cleanliness'] = min(100, pet_dict['cleanliness'] + 15)
        pet_dict['happiness'] = min(100, pet_dict['happiness'] + 15)
        msg = f'{pet_dict["name"]} 梳毛好舒服！'
    
    pet_dict['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    save_pet(pet_dict)
    
    add_diary_entry(pet_id, 'clean', msg)
    update_task_progress('clean')
    
    pet_dict['emoji'] = get_pet_emoji(pet_dict)
    pet_dict['mood'] = get_pet_mood(pet_dict)
    pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
    
    return jsonify(pet_dict)

@app.route('/api/pets/<int:pet_id>/play', methods=['POST'])
def play_with_pet(pet_id):
    data = request.json
    game = data.get('game', 'ball')
    
    db = get_db()
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    if not pet:
        return jsonify({'error': '宠物不存在'}), 404
    
    pet_dict = calculate_offline_stats(dict(pet))
    
    if pet_dict['stage'] == 'egg':
        return jsonify({'error': '宠物还在蛋里，耐心等待孵化吧！'}), 400
    
    if pet_dict['energy'] < 10:
        return jsonify({'error': '宠物太累了，让它休息一下吧'}), 400
    
    if pet_dict['is_sleeping']:
        return jsonify({'error': '宠物正在睡觉'}), 400
    
    games = {
        'ball': {'happiness': 20, 'energy': -15, 'hunger': -5},
        'teaser': {'happiness': 25, 'energy': -10, 'hunger': -3},
        'tickle': {'happiness': 30, 'energy': -5, 'hunger': -2}
    }
    
    if game in games:
        effects = games[game]
        for stat, value in effects.items():
            if stat in pet_dict:
                pet_dict[stat] = max(0, min(100, pet_dict[stat] + value))
    
    messages = {
        'ball': f'{pet_dict["name"]} 追球追得好开心！',
        'teaser': f'{pet_dict["name"]} 玩逗猫棒玩嗨了！',
        'tickle': f'{pet_dict["name"]} 被挠得哈哈大笑！'
    }
    
    pet_dict['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    save_pet(pet_dict)
    
    add_diary_entry(pet_id, 'play', messages.get(game, f'{pet_dict["name"]} 玩得很开心！'))
    update_task_progress('play')
    
    pet_dict['emoji'] = get_pet_emoji(pet_dict)
    pet_dict['mood'] = get_pet_mood(pet_dict)
    pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
    
    return jsonify(pet_dict)

@app.route('/api/pets/<int:pet_id>/sleep', methods=['POST'])
def sleep_pet(pet_id):
    db = get_db()
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    if not pet:
        return jsonify({'error': '宠物不存在'}), 404
    
    pet_dict = calculate_offline_stats(dict(pet))
    
    if pet_dict['stage'] == 'egg':
        return jsonify({'error': '宠物还在蛋里，耐心等待孵化吧！'}), 400
    
    pet_dict['is_sleeping'] = 1
    pet_dict['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    save_pet(pet_dict)
    
    add_diary_entry(pet_id, 'sleep', f'{pet_dict["name"]} 睡着了... 💤')
    
    pet_dict['emoji'] = get_pet_emoji(pet_dict)
    pet_dict['mood'] = get_pet_mood(pet_dict)
    pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
    
    return jsonify(pet_dict)

@app.route('/api/pets/<int:pet_id>/wake', methods=['POST'])
def wake_pet(pet_id):
    db = get_db()
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    if not pet:
        return jsonify({'error': '宠物不存在'}), 404
    
    pet_dict = calculate_offline_stats(dict(pet))
    
    if pet_dict['stage'] == 'egg':
        return jsonify({'error': '宠物还在蛋里，耐心等待孵化吧！'}), 400
    
    pet_dict['is_sleeping'] = 0
    pet_dict['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    save_pet(pet_dict)
    
    pet_dict['emoji'] = get_pet_emoji(pet_dict)
    pet_dict['mood'] = get_pet_mood(pet_dict)
    pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
    
    return jsonify(pet_dict)

@app.route('/api/pets/<int:pet_id>/pet', methods=['POST'])
def pet_pet(pet_id):
    db = get_db()
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    if not pet:
        return jsonify({'error': '宠物不存在'}), 404
    
    pet_dict = calculate_offline_stats(dict(pet))
    
    if pet_dict['stage'] == 'egg':
        pet_dict['emoji'] = get_pet_emoji(pet_dict)
        pet_dict['mood'] = get_pet_mood(pet_dict)
        pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
        return jsonify({**pet_dict, 'message': '蛋晃了晃，好像有什么在里面... 🥚'})
    
    if pet_dict['happiness'] < 30:
        msg = f'{pet_dict["name"]} 不太想理你...'
    else:
        pet_dict['happiness'] = min(100, pet_dict['happiness'] + 5)
        msg = f'{pet_dict["name"]} 蹭了蹭你，很开心！'
    
    pet_dict['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    save_pet(pet_dict)
    
    pet_dict['emoji'] = get_pet_emoji(pet_dict)
    pet_dict['mood'] = get_pet_mood(pet_dict)
    pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
    
    return jsonify({**pet_dict, 'message': msg})

@app.route('/api/shop/items', methods=['GET'])
def get_shop_items():
    return jsonify(ITEMS)

@app.route('/api/shop/buy', methods=['POST'])
def buy_item():
    data = request.json
    item_id = data.get('item_id')
    quantity = data.get('quantity', 1)
    
    if item_id not in ITEMS:
        return jsonify({'error': '无效的物品'}), 400
    
    item = ITEMS[item_id]
    total_cost = item['price'] * quantity
    
    db = get_db()
    player = db.execute('SELECT * FROM player LIMIT 1').fetchone()
    
    if player['coins'] < total_cost:
        return jsonify({'error': '金币不足'}), 400
    
    db.execute('UPDATE player SET coins = coins - ?', (total_cost,))
    
    inv = db.execute('SELECT * FROM inventory WHERE item_id = ?', (item_id,)).fetchone()
    if inv:
        db.execute('UPDATE inventory SET quantity = quantity + ? WHERE item_id = ?', (quantity, item_id))
    else:
        db.execute('INSERT INTO inventory (item_id, quantity) VALUES (?, ?)', (item_id, quantity))
    
    db.commit()
    
    return jsonify({'success': True, 'coins': player['coins'] - total_cost})

@app.route('/api/inventory', methods=['GET'])
def get_inventory():
    db = get_db()
    items = db.execute('SELECT * FROM inventory').fetchall()
    result = {}
    for item in items:
        result[item['item_id']] = item['quantity']
    return jsonify(result)

@app.route('/api/inventory/use', methods=['POST'])
def use_item():
    data = request.json
    item_id = data.get('item_id')
    pet_id = data.get('pet_id')
    
    db = get_db()
    inv = db.execute('SELECT * FROM inventory WHERE item_id = ?', (item_id,)).fetchone()
    if not inv or inv['quantity'] <= 0:
        return jsonify({'error': '物品不足'}), 400
    
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    if not pet:
        return jsonify({'error': '宠物不存在'}), 404
    
    item = ITEMS.get(item_id)
    if not item:
        return jsonify({'error': '无效的物品'}), 400
    
    pet_dict = calculate_offline_stats(dict(pet))
    
    if pet_dict['stage'] == 'egg':
        return jsonify({'error': '宠物还在蛋里，耐心等待孵化吧！'}), 400
    
    effect = item['effect']
    for stat, value in effect.items():
        if stat in pet_dict:
            pet_dict[stat] = max(0, min(100, pet_dict[stat] + value))
    
    pet_dict['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    save_pet(pet_dict)
    
    db.execute('UPDATE inventory SET quantity = quantity - 1 WHERE item_id = ?', (item_id,))
    db.commit()
    
    pet_dict['emoji'] = get_pet_emoji(pet_dict)
    pet_dict['mood'] = get_pet_mood(pet_dict)
    pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
    
    return jsonify(pet_dict)

@app.route('/api/diary', methods=['GET'])
def get_diary():
    db = get_db()
    entries = db.execute('SELECT * FROM diary ORDER BY created_at DESC LIMIT 50').fetchall()
    result = []
    for entry in entries:
        entry_dict = dict(entry)
        pet = db.execute('SELECT name FROM pets WHERE id = ?', (entry['pet_id'],)).fetchone()
        if pet:
            entry_dict['pet_name'] = pet['name']
        result.append(entry_dict)
    return jsonify(result)

@app.route('/api/room', methods=['GET'])
def get_room():
    db = get_db()
    decor = db.execute('SELECT * FROM room_decor LIMIT 1').fetchone()
    if decor:
        result = dict(decor)
        result['furniture'] = json.loads(result['furniture'])
        result['decorations'] = json.loads(result['decorations'])
        result['owned_backgrounds'] = json.loads(result['owned_backgrounds'])
        return jsonify(result)
    return jsonify(None)

@app.route('/api/room/background', methods=['POST'])
def change_background():
    data = request.json
    bg_id = data.get('background')
    
    bg = next((b for b in BACKGROUNDS if b['id'] == bg_id), None)
    if not bg:
        return jsonify({'error': '无效的背景'}), 400
    
    db = get_db()
    decor = db.execute('SELECT * FROM room_decor LIMIT 1').fetchone()
    owned = json.loads(decor['owned_backgrounds'])
    
    if bg_id not in owned:
        player = db.execute('SELECT * FROM player LIMIT 1').fetchone()
        if player['coins'] < bg['price']:
            return jsonify({'error': '金币不足'}), 400
        db.execute('UPDATE player SET coins = coins - ?', (bg['price'],))
        owned.append(bg_id)
        db.execute('UPDATE room_decor SET owned_backgrounds = ?', (json.dumps(owned),))
    
    db.execute('UPDATE room_decor SET background = ?', (bg_id,))
    db.commit()
    
    return jsonify({'success': True})

@app.route('/api/backgrounds', methods=['GET'])
def get_backgrounds():
    return jsonify(BACKGROUNDS)

@app.route('/api/checkin', methods=['POST'])
def daily_checkin():
    db = get_db()
    player = db.execute('SELECT * FROM player LIMIT 1').fetchone()
    today = datetime.now().strftime('%Y-%m-%d')
    
    if player['last_checkin'] == today:
        return jsonify({'error': '今天已经签到过了'}), 400
    
    reward = random.randint(20, 50)
    db.execute('UPDATE player SET coins = coins + ?, last_checkin = ?', (reward, today))
    db.commit()
    
    update_task_progress('checkin')
    
    return jsonify({'success': True, 'reward': reward, 'coins': player['coins'] + reward})

@app.route('/api/advance-day', methods=['POST'])
def advance_day():
    db = get_db()
    pets = db.execute('SELECT * FROM pets').fetchall()
    
    for pet in pets:
        pet_dict = dict(pet)
        pet_dict['age'] += 1
        pet_dict['hunger'] = max(0, pet_dict['hunger'] - 20)
        pet_dict['cleanliness'] = max(0, pet_dict['cleanliness'] - 15)
        pet_dict['happiness'] = max(0, pet_dict['happiness'] - 10)
        pet_dict['energy'] = min(100, pet_dict['energy'] + 30)
        
        if pet_dict['hunger'] < 20 or pet_dict['cleanliness'] < 20 or pet_dict['happiness'] < 20:
            pet_dict['health'] = max(0, pet_dict['health'] - 5)
        
        pet_dict = update_pet_stage(pet_dict)
        pet_dict['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        save_pet(pet_dict)
    
    coin_reward = random.randint(10, 30)
    player = db.execute('SELECT * FROM player LIMIT 1').fetchone()
    db.execute('UPDATE player SET coins = coins + ?, last_checkin = NULL', (coin_reward,))
    db.commit()
    
    return jsonify({
        'success': True,
        'message': f'时间飞逝，一天过去了！获得 {coin_reward} 金币！',
        'coins': player['coins'] + coin_reward
    })

@app.route('/api/pet-types', methods=['GET'])
def get_pet_types():
    return jsonify(PET_TYPES)

INTERACTION_TYPES = [
    {'id': 'play', 'name': '一起玩耍', 'effect': {'happiness': 15}, 'message': '{p1} 和 {p2} 玩得很开心！'},
    {'id': 'share', 'name': '分享零食', 'effect': {'happiness': 10, 'hunger': 5}, 'message': '{p1} 和 {p2} 分享了好吃的！'},
    {'id': 'hug', 'name': '互相抱抱', 'effect': {'happiness': 20}, 'message': '{p1} 和 {p2} 抱抱，很温暖！'},
    {'id': 'chat', 'name': '聊天谈心', 'effect': {'happiness': 12}, 'message': '{p1} 和 {p2} 聊了很多心事！'}
]

@app.route('/api/pets/<int:pet_id>/interact', methods=['POST'])
def interact_pets(pet_id):
    data = request.json
    target_pet_id = data.get('target_id')
    interaction_type = data.get('type', 'play')
    
    if not target_pet_id or pet_id == target_pet_id:
        return jsonify({'error': '请选择另一只宠物互动'}), 400
    
    db = get_db()
    pet1 = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    pet2 = db.execute('SELECT * FROM pets WHERE id = ?', (target_pet_id,)).fetchone()
    
    if not pet1 or not pet2:
        return jsonify({'error': '宠物不存在'}), 404
    
    pet1_dict = calculate_offline_stats(dict(pet1))
    pet2_dict = calculate_offline_stats(dict(pet2))
    
    if pet1_dict['stage'] == 'egg' or pet2_dict['stage'] == 'egg':
        return jsonify({'error': '还没孵化的宠物不能互动哦！'}), 400
    
    if pet1_dict['happiness'] < 20 or pet2_dict['happiness'] < 20:
        return jsonify({'error': '有宠物心情不太好，先哄哄它吧！'}), 400
    
    interaction = next((i for i in INTERACTION_TYPES if i['id'] == interaction_type), INTERACTION_TYPES[0])
    effect = interaction['effect']
    
    for stat, value in effect.items():
        if stat in pet1_dict:
            pet1_dict[stat] = max(0, min(100, pet1_dict[stat] + value))
        if stat in pet2_dict:
            pet2_dict[stat] = max(0, min(100, pet2_dict[stat] + value))
    
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    pet1_dict['last_updated'] = now
    pet2_dict['last_updated'] = now
    
    save_pet(pet1_dict)
    save_pet(pet2_dict)
    
    message = interaction['message'].format(p1=pet1_dict['name'], p2=pet2_dict['name'])
    add_diary_entry(pet_id, 'interact', message)
    
    coin_reward = random.randint(5, 15)
    player = db.execute('SELECT * FROM player LIMIT 1').fetchone()
    db.execute('UPDATE player SET coins = coins + ?', (coin_reward,))
    db.commit()
    
    return jsonify({
        'success': True,
        'message': message,
        'coins': player['coins'] + coin_reward,
        'coin_reward': coin_reward,
        'pet1': pet1_dict,
        'pet2': pet2_dict
    })

@app.route('/api/interaction-types', methods=['GET'])
def get_interaction_types():
    return jsonify(INTERACTION_TYPES)

def update_task_progress(task_type, increment=1):
    with app.app_context():
        db = get_db()
        today = datetime.now().strftime('%Y-%m-%d')
        
        task_map = {
            'feed': 'feed_3',
            'clean': 'clean_2',
            'play': 'play_2',
            'checkin': 'checkin',
            'game': 'play_game'
        }
        
        target_id = task_map.get(task_type)
        if not target_id:
            return
        
        task = db.execute('SELECT * FROM tasks WHERE task_id = ? AND date = ? AND status = ?',
                         (target_id, today, 'active')).fetchone()
        
        if task:
            new_progress = task['progress'] + increment
            status = 'completed' if new_progress >= task['target'] else 'active'
            db.execute('UPDATE tasks SET progress = ?, status = ? WHERE id = ?',
                      (new_progress, status, task['id']))
            db.commit()

def generate_daily_tasks():
    with app.app_context():
        db = get_db()
        today = datetime.now().strftime('%Y-%m-%d')
        
        existing = db.execute('SELECT COUNT(*) FROM tasks WHERE date = ?', (today,)).fetchone()[0]
        if existing > 0:
            return
        
        daily_pool = [t for t in DAILY_TASKS if t['type'] == 'daily']
        selected = random.sample(daily_pool, min(3, len(daily_pool)))
        
        for t in selected:
            db.execute('''INSERT INTO tasks (task_id, name, desc, type, target, reward_coins, reward_item, date)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                      (t['id'], t['name'], t['desc'], t['type'], t['target'],
                       t['reward_coins'], t['reward_item'], today))
        
        streak_task = next((t for t in DAILY_TASKS if t['id'] == 'feed_streak_3'), None)
        if streak_task:
            db.execute('''INSERT INTO tasks (task_id, name, desc, type, target, reward_coins, reward_item, date)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                      (streak_task['id'], streak_task['name'], streak_task['desc'],
                       streak_task['type'], streak_task['target'],
                       streak_task['reward_coins'], streak_task['reward_item'], today))
        
        db.commit()

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    generate_daily_tasks()
    db = get_db()
    today = datetime.now().strftime('%Y-%m-%d')
    tasks = db.execute('SELECT * FROM tasks WHERE date = ? ORDER BY created_at DESC', (today,)).fetchall()
    return jsonify([dict(t) for t in tasks])

@app.route('/api/tasks/<int:task_id>/claim', methods=['POST'])
def claim_task_reward(task_id):
    db = get_db()
    task = db.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    if not task:
        return jsonify({'error': '任务不存在'}), 404
    if task['status'] != 'completed':
        return jsonify({'error': '任务尚未完成'}), 400
    if task['status'] == 'claimed':
        return jsonify({'error': '奖励已领取'}), 400
    
    player = db.execute('SELECT * FROM player LIMIT 1').fetchone()
    coins = player['coins'] + task['reward_coins']
    db.execute('UPDATE player SET coins = ?', (coins,))
    
    if task['reward_item']:
        inv = db.execute('SELECT * FROM inventory WHERE item_id = ?', (task['reward_item'],)).fetchone()
        if inv:
            db.execute('UPDATE inventory SET quantity = quantity + 1 WHERE item_id = ?', (task['reward_item'],))
        else:
            db.execute('INSERT INTO inventory (item_id, quantity) VALUES (?, 1)', (task['reward_item'],))
    
    db.execute('UPDATE tasks SET status = ? WHERE id = ?', ('claimed', task_id))
    db.commit()
    
    return jsonify({
        'success': True,
        'coins': coins,
        'reward_coins': task['reward_coins'],
        'reward_item': task['reward_item']
    })

@app.route('/api/exploration/places', methods=['GET'])
def get_exploration_places():
    return jsonify(EXPLORATION_PLACES)

@app.route('/api/explorations', methods=['GET'])
def get_explorations():
    db = get_db()
    now = datetime.now()
    
    explorations = db.execute('SELECT * FROM explorations ORDER BY created_at DESC LIMIT 10').fetchall()
    result = []
    for exp in explorations:
        exp_dict = dict(exp)
        pet_ids = json.loads(exp_dict['pet_ids'])
        pets = []
        for pid in pet_ids:
            pet = db.execute('SELECT * FROM pets WHERE id = ?', (pid,)).fetchone()
            if pet:
                pet_dict = dict(pet)
                pet_dict['emoji'] = get_pet_emoji(pet_dict)
                pets.append({'id': pet_dict['id'], 'name': pet_dict['name'], 'emoji': pet_dict['emoji']})
        exp_dict['pets'] = pets
        exp_dict['reward_items'] = json.loads(exp_dict['reward_items'])
        
        end_time = datetime.strptime(exp_dict['end_time'], '%Y-%m-%d %H:%M:%S')
        if now >= end_time and exp_dict['status'] == 'ongoing':
            exp_dict['can_claim'] = True
        else:
            exp_dict['can_claim'] = False
        
        place = next((p for p in EXPLORATION_PLACES if p['id'] == exp_dict['place_id']), None)
        if place:
            exp_dict['place_name'] = place['name']
            exp_dict['place_emoji'] = place['emoji']
        
        result.append(exp_dict)
    
    return jsonify(result)

@app.route('/api/exploration/start', methods=['POST'])
def start_exploration():
    data = request.json
    pet_ids = data.get('pet_ids', [])
    place_id = data.get('place_id')
    
    if not pet_ids or len(pet_ids) == 0:
        return jsonify({'error': '请选择至少一只宠物'}), 400
    if len(pet_ids) > 3:
        return jsonify({'error': '最多3只宠物组队'}), 400
    
    place = next((p for p in EXPLORATION_PLACES if p['id'] == place_id), None)
    if not place:
        return jsonify({'error': '无效的探险地点'}), 400
    
    db = get_db()
    
    for pid in pet_ids:
        pet = db.execute('SELECT * FROM pets WHERE id = ?', (pid,)).fetchone()
        if not pet:
            return jsonify({'error': '宠物不存在'}), 404
        pet_dict = calculate_offline_stats(dict(pet))
        if pet_dict['stage'] == 'egg':
            return jsonify({'error': '还没孵化的宠物不能探险'}), 400
        if pet_dict['is_exploring']:
            return jsonify({'error': f'{pet_dict["name"]} 正在探险中'}), 400
        if pet_dict['energy'] < 30:
            return jsonify({'error': f'{pet_dict["name"]} 精力不足，需要休息'}), 400
        if pet_dict['is_stored']:
            return jsonify({'error': f'{pet_dict["name"]} 正在寄存中'}), 400
    
    start_time = datetime.now()
    end_time = start_time + timedelta(seconds=place['duration'])
    
    cursor = db.execute('''INSERT INTO explorations (pet_ids, place_id, start_time, end_time)
                          VALUES (?, ?, ?, ?)''',
                       (json.dumps(pet_ids), place_id,
                        start_time.strftime('%Y-%m-%d %H:%M:%S'),
                        end_time.strftime('%Y-%m-%d %H:%M:%S')))
    
    for pid in pet_ids:
        db.execute('UPDATE pets SET is_exploring = 1 WHERE id = ?', (pid,))
        pet = db.execute('SELECT * FROM pets WHERE id = ?', (pid,)).fetchone()
        add_diary_entry(pid, 'exploration', f'{pet["name"]} 出发去{place["name"]}探险了！', db)
    
    db.commit()
    
    return jsonify({
        'success': True,
        'exploration_id': cursor.lastrowid,
        'end_time': end_time.strftime('%Y-%m-%d %H:%M:%S')
    })

@app.route('/api/exploration/<int:exp_id>/claim', methods=['POST'])
def claim_exploration(exp_id):
    db = get_db()
    exp = db.execute('SELECT * FROM explorations WHERE id = ?', (exp_id,)).fetchone()
    if not exp:
        return jsonify({'error': '探险记录不存在'}), 404
    if exp['status'] != 'ongoing':
        return jsonify({'error': '奖励已领取'}), 400
    
    now = datetime.now()
    end_time = datetime.strptime(exp['end_time'], '%Y-%m-%d %H:%M:%S')
    if now < end_time:
        return jsonify({'error': '探险还未结束'}), 400
    
    place = next((p for p in EXPLORATION_PLACES if p['id'] == exp['place_id']), None)
    coin_reward = random.randint(place['coin_reward'][0], place['coin_reward'][1])
    
    reward_items = []
    pet_ids = json.loads(exp['pet_ids'])
    for _ in pet_ids:
        if random.random() < place['item_chance']:
            reward_items.append(random.choice(EXPLORATION_ITEMS))
    
    player = db.execute('SELECT * FROM player LIMIT 1').fetchone()
    new_coins = player['coins'] + coin_reward
    db.execute('UPDATE player SET coins = ?', (new_coins,))
    
    for item_id in reward_items:
        inv = db.execute('SELECT * FROM inventory WHERE item_id = ?', (item_id,)).fetchone()
        if inv:
            db.execute('UPDATE inventory SET quantity = quantity + 1 WHERE item_id = ?', (item_id,))
        else:
            db.execute('INSERT INTO inventory (item_id, quantity) VALUES (?, 1)', (item_id,))
    
    for pid in pet_ids:
        db.execute('UPDATE pets SET is_exploring = 0 WHERE id = ?', (pid,))
        pet = db.execute('SELECT * FROM pets WHERE id = ?', (pid,)).fetchone()
        pet_dict = calculate_offline_stats(dict(pet))
        pet_dict['energy'] = max(0, pet_dict['energy'] - 20)
        pet_dict['happiness'] = min(100, pet_dict['happiness'] + 10)
        pet_dict['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        save_pet(pet_dict, db)
        add_diary_entry(pid, 'exploration', f'{pet_dict["name"]} 探险回来啦！带回了宝物~', db)
    
    db.execute('''UPDATE explorations SET status = 'completed', reward_coins = ?, reward_items = ?
                  WHERE id = ?''',
               (coin_reward, json.dumps(reward_items), exp_id))
    db.commit()
    
    return jsonify({
        'success': True,
        'coins': new_coins,
        'reward_coins': coin_reward,
        'reward_items': reward_items
    })

@app.route('/api/pets/stored', methods=['GET'])
def get_stored_pets():
    db = get_db()
    stored = db.execute('SELECT * FROM stored_pets').fetchall()
    result = []
    for s in stored:
        pet = db.execute('SELECT * FROM pets WHERE id = ?', (s['pet_id'],)).fetchone()
        if pet:
            pet_dict = calculate_offline_stats(dict(pet))
            pet_dict = update_pet_stage(pet_dict)
            pet_dict['emoji'] = get_pet_emoji(pet_dict)
            pet_dict['mood'] = get_pet_mood(pet_dict)
            pet_dict['stage_name'] = get_stage_name(pet_dict['stage'])
            pet_dict['stored_at'] = s['stored_at']
            result.append(pet_dict)
    return jsonify(result)

@app.route('/api/pets/<int:pet_id>/store', methods=['POST'])
def store_pet(pet_id):
    db = get_db()
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    if not pet:
        return jsonify({'error': '宠物不存在'}), 404
    if pet['is_stored']:
        return jsonify({'error': '宠物已在寄存中'}), 400
    if pet['is_exploring']:
        return jsonify({'error': '宠物正在探险中，无法寄存'}), 400
    
    db.execute('UPDATE pets SET is_stored = 1, is_active = 0 WHERE id = ?', (pet_id,))
    db.execute('INSERT INTO stored_pets (pet_id) VALUES (?)', (pet_id,))
    
    remaining = db.execute('SELECT * FROM pets WHERE is_stored = 0 AND is_exploring = 0').fetchall()
    if remaining:
        db.execute('UPDATE pets SET is_active = 1 WHERE id = ?', (remaining[0]['id'],))
    
    add_diary_entry(pet_id, 'store', f'{pet["name"]} 被寄存起来了...', db)
    db.commit()
    return jsonify({'success': True})

@app.route('/api/pets/<int:pet_id>/take-back', methods=['POST'])
def take_back_pet(pet_id):
    db = get_db()
    stored = db.execute('SELECT * FROM stored_pets WHERE pet_id = ?', (pet_id,)).fetchone()
    if not stored:
        return jsonify({'error': '该宠物不在寄存中'}), 404
    
    count = db.execute('SELECT COUNT(*) FROM pets WHERE is_stored = 0 AND is_exploring = 0').fetchone()[0]
    if count >= 3:
        return jsonify({'error': '随身携带的宠物已达上限(3只)'}), 400
    
    db.execute('UPDATE pets SET is_stored = 0 WHERE id = ?', (pet_id,))
    db.execute('DELETE FROM stored_pets WHERE pet_id = ?', (pet_id,))
    
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    add_diary_entry(pet_id, 'store', f'{pet["name"]} 回到了你的身边！', db)
    db.commit()
    return jsonify({'success': True})

@app.route('/api/pets/<int:pet_id>/give-away', methods=['POST'])
def give_away_pet(pet_id):
    db = get_db()
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    if not pet:
        return jsonify({'error': '宠物不存在'}), 404
    if pet['is_exploring']:
        return jsonify({'error': '宠物正在探险中'}), 400
    
    db.execute('DELETE FROM stored_pets WHERE pet_id = ?', (pet_id,))
    db.execute('DELETE FROM pets WHERE id = ?', (pet_id,))
    db.execute('DELETE FROM diary WHERE pet_id = ?', (pet_id,))
    
    remaining = db.execute('SELECT * FROM pets WHERE is_stored = 0 AND is_exploring = 0').fetchall()
    if remaining:
        db.execute('UPDATE pets SET is_active = 1 WHERE id = ?', (remaining[0]['id'],))
    
    player = db.execute('SELECT * FROM player LIMIT 1').fetchone()
    bonus_coins = 30
    db.execute('UPDATE player SET coins = coins + ?', (bonus_coins,))
    
    db.commit()
    return jsonify({'success': True, 'coins': player['coins'] + bonus_coins, 'bonus': bonus_coins})

@app.route('/api/pets/<int:pet_id>', methods=['DELETE'])
def delete_pet(pet_id):
    db = get_db()
    pet = db.execute('SELECT * FROM pets WHERE id = ?', (pet_id,)).fetchone()
    if not pet:
        return jsonify({'error': '宠物不存在'}), 404
    
    db.execute('DELETE FROM stored_pets WHERE pet_id = ?', (pet_id,))
    db.execute('DELETE FROM pets WHERE id = ?', (pet_id,))
    db.execute('DELETE FROM diary WHERE pet_id = ?', (pet_id,))
    
    remaining = db.execute('SELECT * FROM pets WHERE is_stored = 0 AND is_exploring = 0').fetchall()
    if remaining:
        db.execute('UPDATE pets SET is_active = 1 WHERE id = ?', (remaining[0]['id'],))
    
    db.commit()
    return jsonify({'success': True})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5001, debug=True)
