"""
简化的HTTP API服务器

为Java后端提供HTTP接口调用Python推荐算法
"""

from flask import Flask, request, jsonify
from similar_news_api_simple import get_similar_news_ids
import logging

app = Flask(__name__)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/api/similar-news/<int:news_id>', methods=['GET'])
def get_similar_news(news_id):
    """
    获取相似新闻接口
    
    URL: GET /api/similar-news/546978?top_n=5
    返回: {"success": true, "recommended_ids": [123, 456, 789], "count": 3}
    """
    try:
        top_n = request.args.get('top_n', 5, type=int)
        
        logger.info(f"获取相似新闻: news_id={news_id}, top_n={top_n}")
        
        # 调用推荐算法
        recommended_ids = get_similar_news_ids(news_id, top_n=top_n)
        
        return jsonify({
            'success': True,
            'news_id': news_id,
            'recommended_ids': recommended_ids,
            'count': len(recommended_ids)
        })
        
    except Exception as e:
        logger.error(f"推荐失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'recommended_ids': []
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    print("启动相似新闻推荐API服务...")
    print("接口: GET /api/similar-news/<news_id>?top_n=5")
    print("健康检查: GET /health")
    print("服务地址: http://0.0.0.0:8081")
    
    # 允许外部访问：host='0.0.0.0'
    app.run(host='0.0.0.0', port=8081, debug=False)