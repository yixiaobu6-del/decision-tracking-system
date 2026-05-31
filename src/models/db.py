"""
决策记录追踪系统 - 数据库模型（SQLite）
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path


class DecisionDB:
    """决策数据库管理"""

    def __init__(self, db_path: str = None):
        """
        初始化数据库

        Args:
            db_path: 数据库文件路径，默认使用项目目录下的 decisions.db
        """
        if db_path is None:
            db_path = str(Path(__file__).parent.parent.parent / 'decisions.db')
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                context TEXT,
                options TEXT,
                chosen_option TEXT,
                decision_maker TEXT,
                expected_outcome TEXT,
                status TEXT DEFAULT 'pending',
                actual_outcome TEXT,
                review_notes TEXT,
                quality_score INTEGER,
                lessons_learned TEXT,
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                decided_at TIMESTAMP,
                reviewed_at TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS decision_tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                color TEXT DEFAULT '#6366f1'
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS decision_comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                decision_id INTEGER NOT NULL,
                author TEXT,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (decision_id) REFERENCES decisions(id)
            )
        ''')

        conn.commit()
        conn.close()

        print(f"[数据库] 已初始化: {self.db_path}")

    def create_decision(self, data: dict) -> int:
        """
        创建决策记录

        Args:
            data: 决策数据

        Returns:
            新记录的ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        options_json = json.dumps(data.get('options', []), ensure_ascii=False)
        tags_json = json.dumps(data.get('tags', []), ensure_ascii=False)

        cursor.execute('''
            INSERT INTO decisions (title, context, options, chosen_option,
                decision_maker, expected_outcome, tags, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['title'],
            data.get('context', ''),
            options_json,
            data.get('chosen_option', ''),
            data.get('decision_maker', ''),
            data.get('expected_outcome', ''),
            tags_json,
            datetime.now().isoformat()
        ))

        decision_id = cursor.lastrowid
        conn.commit()
        conn.close()

        print(f"[决策] 已创建: ID={decision_id}, 标题={data['title']}")
        return decision_id

    def get_decision(self, decision_id: int) -> dict:
        """
        获取单个决策记录

        Args:
            decision_id: 决策ID

        Returns:
            决策记录
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM decisions WHERE id = ?', (decision_id,))
        row = cursor.fetchone()
        conn.close()

        if row:
            decision = dict(row)
            decision['options'] = json.loads(decision.get('options', '[]'))
            decision['tags'] = json.loads(decision.get('tags', '[]'))
            return decision

        return None

    def list_decisions(self, status: str = None, limit: int = 50,
                       offset: int = 0) -> list:
        """
        列出决策记录

        Args:
            status: 过滤状态
            limit: 返回数量
            offset: 偏移量

        Returns:
            决策记录列表
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if status:
            cursor.execute('''
                SELECT * FROM decisions WHERE status = ?
                ORDER BY created_at DESC LIMIT ? OFFSET ?
            ''', (status, limit, offset))
        else:
            cursor.execute('''
                SELECT * FROM decisions ORDER BY created_at DESC LIMIT ? OFFSET ?
            ''', (limit, offset))

        rows = cursor.fetchall()
        conn.close()

        decisions = []
        for row in rows:
            decision = dict(row)
            decision['options'] = json.loads(decision.get('options', '[]'))
            decision['tags'] = json.loads(decision.get('tags', '[]'))
            decisions.append(decision)

        return decisions

    def update_decision(self, decision_id: int, data: dict) -> bool:
        """
        更新决策记录

        Args:
            decision_id: 决策ID
            data: 更新数据

        Returns:
            是否成功
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        fields = []
        values = []

        for key, value in data.items():
            if key in ('options', 'tags') and isinstance(value, (list, dict)):
                value = json.dumps(value, ensure_ascii=False)
            fields.append(f'{key} = ?')
            values.append(value)

        values.append(decision_id)

        cursor.execute(f'''
            UPDATE decisions SET {', '.join(fields)}, updated_at = ?
            WHERE id = ?
        ''', values + [datetime.now().isoformat()])

        affected = cursor.rowcount
        conn.commit()
        conn.close()

        return affected > 0

    def review_decision(self, decision_id: int, data: dict) -> bool:
        """
        复盘决策

        Args:
            decision_id: 决策ID
            data: 复盘数据（quality_score, actual_outcome, review_notes等）
        """
        data['status'] = 'completed'
        data['reviewed_at'] = datetime.now().isoformat()
        return self.update_decision(decision_id, data)

    def delete_decision(self, decision_id: int) -> bool:
        """删除决策记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM decisions WHERE id = ?', (decision_id,))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        return affected > 0

    def get_stats(self) -> dict:
        """获取统计数据"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT COUNT(*) FROM decisions')
        total = cursor.fetchone()[0]

        cursor.execute('''
            SELECT status, COUNT(*) FROM decisions GROUP BY status
        ''')
        status_counts = dict(cursor.fetchall())

        cursor.execute('''
            SELECT AVG(quality_score) FROM decisions
            WHERE quality_score IS NOT NULL
        ''')
        avg_quality = cursor.fetchone()[0] or 0

        conn.close()

        return {
            'total_decisions': total,
            'status_distribution': status_counts,
            'average_quality_score': round(avg_quality, 1),
            'completed': status_counts.get('completed', 0),
            'in_progress': status_counts.get('in_progress', 0),
            'pending': status_counts.get('pending', 0),
            'abandoned': status_counts.get('abandoned', 0)
        }

    def add_tag(self, name: str, color: str = '#6366f1') -> int:
        """添加标签"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT OR IGNORE INTO decision_tags (name, color) VALUES (?, ?)',
            (name, color)
        )
        conn.commit()
        tag_id = cursor.lastrowid
        conn.close()
        return tag_id


if __name__ == '__main__':
    db = DecisionDB()

    # 创建示例决策
    sample = {
        'title': '选择技术栈方案',
        'context': '新项目需要决定Web框架的选择，需要在性能和开发效率之间平衡',
        'options': [
            {'name': 'Flask + SQLAlchemy', 'pros': '轻量、灵活、学习曲线低', 'cons': '缺少开箱即用功能'},
            {'name': 'FastAPI + SQLModel', 'pros': '高性能、自动文档生成、类型安全', 'cons': '相对较新'},
            {'name': 'Django', 'pros': '功能完善、社区成熟', 'cons': '较重、灵活性较低'}
        ],
        'chosen_option': 'FastAPI + SQLModel',
        'decision_maker': '技术负责人',
        'expected_outcome': '开发效率提升30%，API文档自动生成',
        'tags': ['技术', '架构']
    }

    decision_id = db.create_decision(sample)
    print(f"已创建示例决策, ID: {decision_id}")

    stats = db.get_stats()
    print(f"\n统计: {stats}")

    print("\n决策列表:")
    for d in db.list_decisions():
        print(f"  [{d['id']}] {d['title']} - {d['status']}")