import peewee
from flask import Blueprint, jsonify, request
from app.Controllers.CommentController import CommentController
from app.Controllers.TokenController import TokenController

comment_bp = Blueprint('comments', __name__, url_prefix='/api/comments')


# GET /api/comments - Список комментариев (с фильтрами)
@comment_bp.route('/', methods=['GET'])
def get_comments():
    """Получить список комментариев с фильтрами"""
    article_id = request.args.get('article_id', type=int)
    author_id = request.args.get('author_id', type=int)
    is_approved = request.args.get('is_approved', type=str)

    # Преобразуем is_approved в boolean
    is_approved_bool = None
    if is_approved:
        is_approved_bool = is_approved.lower() == 'true'

    # Используем контроллер с фильтрами
    comments = CommentController.get(
        article_id=article_id,
        author_id=author_id,
        is_approved=is_approved_bool
    )

    # Сериализуем комментарии
    comments_list = []
    for comment in comments:
        comments_list.append({
            'id': comment.id,
            'content': comment.content,
            'author': comment.author.username,
            'article_id': comment.article.id,
            'article_title': comment.article.title,
            'is_approved': comment.is_approved,
            'created_at': comment.created_at,
            'updated_at': comment.updated_at,
        })

    return jsonify({
        'success': True,
        'comments': comments_list,
        'total': len(comments_list)
    }), 200


# POST /api/comments - Создание комментария
@comment_bp.route('/', methods=['POST'])
@TokenController.requeired  # ← Используем твой декоратор
def create_comment(user, token):
    """Создать новый комментарий"""
    try:
        if not request.is_json:
            return jsonify({
                "success": False,
                "error": "Нет данных"
            }), 422

        comment_data = request.get_json()
        if comment_data is None:
            return jsonify({
                "success": False,
                "error": "Нет данных"
            }), 422

        content = comment_data['content']
        article_id = comment_data['article_id']

        # Создаем комментарий через контроллер
        comment = CommentController.add(
            content=content,
            author=user['user_id'],  # user уже содержит user_id
            article=article_id
        )

        return jsonify({
            "success": True,
            "message": "Комментарий создан",
            "comment_id": comment.id
        }), 201

    except ValueError as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Ошибка при создании комментария: {str(e)}"
        }), 500


# PUT /api/comments/{id} - Обновление комментария
@comment_bp.route('/<int:id>', methods=['PUT'])
@TokenController.requeired  # ← Используем твой декоратор
def update_comment(id, user, token):
    """Обновить комментарий"""
    try:
        comment = CommentController.show(id)
        if comment is None:
            return jsonify({
                'success': False,
                'error': "Комментарий не найден"
            }), 404

        # Проверяем права - только автор или админ
        if comment.author.id != user['user_id'] and user.get('role') != 'admin':
            return jsonify({
                'success': False,
                'error': "Недостаточно прав для редактирования"
            }), 403

        if not request.is_json:
            return jsonify({
                "success": False,
                "error": "Нет данных"
            }), 422

        comment_data = request.get_json()
        if comment_data is None:
            return jsonify({
                "success": False,
                "error": "Нет данных"
            }), 422

        # Обновляем комментарий через контроллер
        CommentController.update(id, **comment_data)

        # Получаем обновленный комментарий
        updated_comment = CommentController.show(id)

        return jsonify({
            "success": True,
            "message": "Комментарий обновлен",
            'comment': {
                'id': updated_comment.id,
                'content': updated_comment.content,
                'is_approved': updated_comment.is_approved,
                'updated_at': updated_comment.updated_at,
            }
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Ошибка при обновлении: {str(e)}"
        }), 500


# DELETE /api/comments/{id} - Удаление комментария
@comment_bp.route("/<int:id>", methods=['DELETE'])
@TokenController.requeired  # ← Используем твой декоратор
def delete_comment(id, user, token):
    """Удалить комментарий"""
    try:
        comment = CommentController.show(id)
        if comment is None:
            return jsonify({
                'success': False,
                'error': "Комментарий не найден"
            }), 404

        # Проверяем права - автор комментария, автор статьи или админ
        is_author = comment.author.id == user['user_id']
        is_article_author = comment.article.author.id == user['user_id']
        is_admin = user.get('role') == 'admin'

        if not (is_author or is_article_author or is_admin):
            return jsonify({
                'success': False,
                'error': "Недостаточно прав для удаления"
            }), 403

        # Удаляем через контроллер
        CommentController.delete(id)

        return jsonify({
            "success": True,
            "message": "Комментарий удален"
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Ошибка при удалении: {str(e)}"
        }), 500