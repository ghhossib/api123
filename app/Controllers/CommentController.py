from app.Models.Comment import Comment
from app.Models.Article import Article
from app.Models.Users import User


class CommentController:

    @classmethod
    def get(cls, article_id=None, author_id=None, is_approved=None):
        """Получить комментарии с фильтрами"""
        query = Comment.select()

        if article_id:
            query = query.where(Comment.article == article_id)
        if author_id:
            query = query.where(Comment.author == author_id)
        if is_approved is not None:
            query = query.where(Comment.is_approved == is_approved)

        return query.order_by(Comment.created_at.desc())

    @classmethod
    def add(cls, content, author, article):
        """Создать новый комментарий"""
        # Проверяем существование статьи
        article_obj = Article.get_or_none(Article.id == article)
        if not article_obj:
            raise ValueError("Статья не найдена")

        # Создаем комментарий
        comment = Comment.create(
            content=content,
            author=author,
            article=article,
            is_approved=False
        )
        return comment

    @classmethod
    def show(cls, id):
        """Получить комментарий по ID"""
        return Comment.get_or_none(id)

    @classmethod
    def update(cls, id, **kwargs):
        """Обновить комментарий"""
        Comment.update(**kwargs).where(Comment.id == id).execute()

    @classmethod
    def delete(cls, id):
        """Удалить комментарий"""
        Comment.delete().where(Comment.id == id).execute()

    @classmethod
    def get_article_comments(cls, article_id):
        """Получить комментарии статьи (для роута /api/articles/{id}/comments)"""
        return Comment.select().where(Comment.article == article_id).order_by(Comment.created_at.desc())

    @classmethod
    def approve(cls, id):
        """Одобрить комментарий"""
        Comment.update({Comment.is_approved: True}).where(Comment.id == id).execute()

    @classmethod
    def get_comments_count(cls, article_id):
        """Получить количество комментариев статьи"""
        return Comment.select().where(Comment.article == article_id).count()


if __name__ == "__main__":
    # Тестирование
    comments = CommentController.get()
    for comment in comments:
        print(f"Комментарий: {comment.content}, Статья: {comment.article.title}")