from flask import Flask, request, jsonify
from models import db, Todo
from config import config
import os
from sqlalchemy import desc, text

def create_app(config_name=None):
    # Set environment (development, production)
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    # Initialize Flask app with config
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    db.init_app(app)

    # Health check endpoint (required for load balancer)
    @app.route('/health', methods=['GET'])
    def health_check():
        try:
            # Test database connectivity
            db.session.execute(text('SELECT 1'))
            db.session.commit()
            return jsonify({'status': 'healthy', 'database': 'connected'}), 200
        except Exception as e:
            return jsonify({'status': 'unhealthy', 'error': str(e)}), 500

    # Get all todos (newest first)
    @app.route('/api/todos', methods=['GET'])
    def get_todos():
        try:
            # Fetch todos sorted by most recently updated
            todos = Todo.query.order_by(desc(Todo.updated_at)).all()
            return jsonify([todo.to_dict() for todo in todos]), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # Create new todo
    @app.route('/api/todos', methods=['POST'])
    def create_todo():
        try:
            data = request.get_json()
            # Validate required fields
            if not data or 'title' not in data:
                return jsonify({'error': 'Title is required'}), 400
            
            # Create and save new todo
            todo = Todo(
                title=data['title'],
                description=data.get('description', '')
            )
            db.session.add(todo)
            db.session.commit()
            return jsonify(todo.to_dict()), 201
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    # Get specific todo by ID
    @app.route('/api/todos/<int:todo_id>', methods=['GET'])
    def get_todo(todo_id):
        try:
            # Find todo or return 404 if not found
            todo = Todo.query.get_or_404(todo_id)
            return jsonify(todo.to_dict()), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    # Update existing todo
    @app.route('/api/todos/<int:todo_id>', methods=['PUT'])
    def update_todo(todo_id):
        try:
            todo = Todo.query.get_or_404(todo_id)
            data = request.get_json()
            
            # Update only provided fields
            if 'title' in data:
                todo.title = data['title']
            if 'description' in data:
                todo.description = data['description']
            if 'completed' in data:
                todo.completed = data['completed']
            
            db.session.commit()
            return jsonify(todo.to_dict()), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    # Delete todo by ID
    @app.route('/api/todos/<int:todo_id>', methods=['DELETE'])
    def delete_todo(todo_id):
        try:
            # Find and delete todo
            todo = Todo.query.get_or_404(todo_id)
            db.session.delete(todo)
            db.session.commit()
            return jsonify({'message': 'Todo deleted successfully'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': str(e)}), 500

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()  # Create database tables if they don't exist
    app.run(host='0.0.0.0', port=8000, debug=True)