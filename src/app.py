"""
决策记录追踪系统 - Flask Web应用
"""

import json
import sys
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, jsonify

sys.path.insert(0, str(Path(__file__).parent.parent))
from src.models.db import DecisionDB

app = Flask(__name__)
db = DecisionDB()


@app.route('/')
def index() -> str:
    """首页 - 决策列表"""
    decisions = db.list_decisions(limit=20)
    stats = db.get_stats()
    return render_template('list.html', decisions=decisions, stats=stats)


@app.route('/decision/create', methods=['GET', 'POST'])
def create() -> str:
    """创建决策"""
    if request.method == 'POST':
        data = {
            'title': request.form['title'],
            'context': request.form['context'],
            'options': [o.strip() for o in request.form['options'].split('\n') if o.strip()],
            'chosen_option': request.form.get('chosen_option', ''),
            'decision_maker': request.form.get('decision_maker', ''),
            'expected_outcome': request.form.get('expected_outcome', ''),
            'tags': [t.strip() for t in request.form.get('tags', '').split(',') if t.strip()]
        }

        decision_id = db.create_decision(data)
        return redirect(url_for('detail', decision_id=decision_id))

    return render_template('create.html')


@app.route('/decision/<int:decision_id>')
def detail(decision_id: int) -> str:
    """决策详情"""
    decision = db.get_decision(decision_id)
    if not decision:
        return '决策记录不存在', 404
    return render_template('detail.html', decision=decision)


@app.route('/decision/<int:decision_id>/review', methods=['GET', 'POST'])
def review(decision_id: int) -> str:
    """复盘决策"""
    if request.method == 'POST':
        data = {
            'actual_outcome': request.form.get('actual_outcome', ''),
            'review_notes': request.form.get('review_notes', ''),
            'quality_score': int(request.form.get('quality_score', 0)),
            'lessons_learned': request.form.get('lessons_learned', '')
        }
        db.review_decision(decision_id, data)
        return redirect(url_for('detail', decision_id=decision_id))

    decision = db.get_decision(decision_id)
    if not decision:
        return '决策记录不存在', 404
    return render_template('review.html', decision=decision)


@app.route('/decision/<int:decision_id>/delete', methods=['POST'])
def delete(decision_id: int) -> str:
    """删除决策"""
    db.delete_decision(decision_id)
    return redirect(url_for('index'))


@app.route('/api/decisions')
def api_decisions() -> str:
    """API - 决策列表"""
    decisions = db.list_decisions()
    return jsonify(decisions)


@app.route('/api/stats')
def api_stats() -> str:
    """API - 统计数据"""
    stats = db.get_stats()
    return jsonify(stats)


if __name__ == '__main__':
    # 确保数据库已初始化
    db._init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)