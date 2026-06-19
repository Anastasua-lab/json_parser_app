from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)
JSON_FILE_PATH = 'data.json'

def load_data():
    """Загружает данные из JSON-файла."""
    if os.path.exists(JSON_FILE_PATH):
        with open(JSON_FILE_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []


def save_data(data):
    """Сохраняет данные в JSON-файл."""
    with open(JSON_FILE_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


@app.route('/items', methods=['GET'])
def get_all_items():
    """Возвращает все элементы."""
    data = load_data()
    return jsonify(data), 200


@app.route('/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    """Возвращает элемент по ID."""
    data = load_data()
    for item in data:
        if item.get('id') == item_id:
            return jsonify(item), 200
    return jsonify({'error': 'Item not found'}), 404


@app.route('/items', methods=['POST'])
def create_item():
    """Создает новый элемент."""
    if not request.is_json:
        return jsonify({'error': 'Request must be JSON'}), 400
    
    new_item_data = request.get_json()
    
    required_fields = ['name', 'description', 'price']
    for field in required_fields:
        if field not in new_item_data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    data = load_data()
    max_id = max([item.get('id', 0) for item in data]) if data else 0
    new_id = max_id + 1
    
    new_item = {
        'id': new_id,
        'name': new_item_data['name'],
        'description': new_item_data['description'],
        'price': float(new_item_data['price'])
    }
    
    data.append(new_item)
    save_data(data)
    return jsonify(new_item), 201


@app.route('/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    """Обновляет существующий элемент."""
    if not request.is_json:
        return jsonify({'error': 'Request must be JSON'}), 400
    
    updated_data = request.get_json()
    data = load_data()
    
    for i, item in enumerate(data):
        if item.get('id') == item_id:
            if 'name' in updated_data:
                data[i]['name'] = updated_data['name']
            if 'description' in updated_data:
                data[i]['description'] = updated_data['description']
            if 'price' in updated_data:
                data[i]['price'] = float(updated_data['price'])
            
            save_data(data)
            return jsonify(data[i]), 200
    
    return jsonify({'error': 'Item not found'}), 404


@app.route('/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    """Удаляет элемент."""
    data = load_data()
    original_length = len(data)
    
    data = [item for item in data if item.get('id') != item_id]
    
    if len(data) == original_length:
        return jsonify({'error': 'Item not found'}), 404
    
    save_data(data)
    return '', 204


# ===== НОВЫЙ МАРШРУТ ДЛЯ ФИЛЬТРАЦИИ =====
@app.route('/items/filter', methods=['GET'])
def filter_items():
    """Фильтрует элементы по параметрам: min_price, max_price, search."""
    # Получение параметров из URL
    min_price_str = request.args.get('min_price')
    max_price_str = request.args.get('max_price')
    search_term = request.args.get('search')
    
    # Преобразование min_price в число с проверкой
    min_price = None
    if min_price_str is not None:
        try:
            min_price = float(min_price_str)
        except ValueError:
            return jsonify({'error': 'min_price must be a number'}), 400
    
    # Преобразование max_price в число с проверкой
    max_price = None
    if max_price_str is not None:
        try:
            max_price = float(max_price_str)
        except ValueError:
            return jsonify({'error': 'max_price must be a number'}), 400
    
    # Загрузка всех данных
    all_items = load_data()
    
    # Фильтрация элементов
    filtered_items = []
    for item in all_items:
        price = item.get('price', 0)
        name = item.get('name', '')
        description = item.get('description', '')
        
        name_lower = name.lower()
        desc_lower = description.lower()
        
        # Проверка минимальной цены
        if min_price is not None and price < min_price:
            continue
        
        # Проверка максимальной цены
        if max_price is not None and price > max_price:
            continue
        
        # Проверка поискового запроса
        if search_term is not None and search_term.strip():
            search_lower = search_term.lower().strip()
            if search_lower not in name_lower and search_lower not in desc_lower:
                continue
        
        filtered_items.append(item)
    
    return jsonify(filtered_items), 200


if __name__ == '__main__':
    app.run(debug=True, port=5000)






