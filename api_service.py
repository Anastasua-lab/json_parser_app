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
    
    # Проверка обязательных полей
    required_fields = ['name', 'description', 'price']
    for field in required_fields:
        if field not in new_item_data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    data = load_data()
    
    # Находим максимальный ID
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
            # Обновляем поля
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


if __name__ == '__main__':
    app.run(debug=True, port=5000)





