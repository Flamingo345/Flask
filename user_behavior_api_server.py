"""
用户行为推荐HTTP API服务器

为Java后端提供HTTP接口调用Python用户行为推荐算法
"""

from flask import Flask, request, jsonify
from user_behavior_api_simple import (
    get_behavior_recommendations, 
    get_behavior_recommendations_details,
    get_user_interest_profile,
    analyze_user_behavior,
    get_behavior_api_status
)
import logging

app = Flask(__name__)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/api/behavior-recommendations', methods=['GET'])
def get_behavior_recommendations_api():
    """
    获取用户行为推荐接口
    
    URL: GET /api/behavior-recommendations?user_id=111&top_n=5&behavior_days=30&news_pool_days=60
    URL: GET /api/behavior-recommendations?session_id=test_session&top_n=5
    返回: {"success": true, "recommended_ids": [123, 456, 789], "count": 3}
    """
    try:
        # 获取请求参数
        user_id = request.args.get('user_id', type=int)
        top_n = request.args.get('top_n', 5, type=int)
        behavior_days = request.args.get('behavior_days', 30, type=int)
        news_pool_days = request.args.get('news_pool_days', 60, type=int)
        
        # 验证参数
        if not user_id:
            return jsonify({
                'success': False,
                'error': '必须提供user_id参数',
                'recommended_ids': []
            }), 400
        
        # 调用推荐算法（添加超时监控）
        import time
        start_time = time.time()
        print(f"🔄 开始为用户 {user_id} 生成推荐...")
        
        try:
            recommended_ids = get_behavior_recommendations(
                user_id=user_id,
                top_n=top_n,
                behavior_days=behavior_days,
                news_pool_days=news_pool_days
            )
            elapsed_time = time.time() - start_time
            print(f"⏱️  推荐耗时: {elapsed_time:.2f}秒")
            
            # 输出重要结果
            if recommended_ids:
                print(f"✅ 用户 {user_id} 推荐成功: {recommended_ids}")
            else:
                print(f"⚠️  用户 {user_id} 未获得推荐")
                
        except Exception as algo_error:
            elapsed_time = time.time() - start_time
            print(f"❌ 推荐算法异常 (耗时{elapsed_time:.2f}秒): {algo_error}")
            raise algo_error
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'recommended_ids': recommended_ids,
            'count': len(recommended_ids),
            'parameters': {
                'top_n': top_n,
                'behavior_days': behavior_days,
                'news_pool_days': news_pool_days
            }
        })
        
    except Exception as e:
        print(f"❌ 用户 {user_id} 推荐失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'recommended_ids': []
        }), 500

@app.route('/api/behavior-recommendations/details', methods=['GET'])
def get_behavior_recommendations_details_api():
    """
    获取用户行为推荐详细信息接口
    
    URL: GET /api/behavior-recommendations/details?user_id=111&top_n=5
    返回: {"success": true, "recommendations": [...], "count": 3}
    """
    try:
        # 获取请求参数
        user_id = request.args.get('user_id', type=int)
        top_n = request.args.get('top_n', 5, type=int)
        behavior_days = request.args.get('behavior_days', 30, type=int)
        news_pool_days = request.args.get('news_pool_days', 60, type=int)
        
        # 验证参数
        if not user_id:
            return jsonify({
                'success': False,
                'error': '必须提供user_id参数',
                'recommendations': []
            }), 400
        
        # 调用推荐算法
        recommendations = get_behavior_recommendations_details(
            user_id=user_id,
            top_n=top_n,
            behavior_days=behavior_days,
            news_pool_days=news_pool_days
        )
        
        # 输出重要结果
        if recommendations:
            rec_ids = [r.get('id') for r in recommendations if r.get('id')]
            print(f"✅ 用户 {user_id} 推荐详情: {rec_ids}")
        else:
            print(f"⚠️  用户 {user_id} 未获得推荐详情")
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'recommendations': recommendations,
            'count': len(recommendations),
            'parameters': {
                'top_n': top_n,
                'behavior_days': behavior_days,
                'news_pool_days': news_pool_days
            }
        })
        
    except Exception as e:
        print(f"❌ 用户 {user_id} 推荐详情失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'recommendations': []
        }), 500

@app.route('/api/user-interest-profile', methods=['GET'])
def get_user_interest_profile_api():
    """
    获取用户兴趣画像接口
    
    URL: GET /api/user-interest-profile?user_id=111&days=30
    返回: {"success": true, "profile": {...}}
    """
    try:
        # 获取请求参数
        user_id = request.args.get('user_id', type=int)
        days = request.args.get('days', 30, type=int)
        
        # 验证参数
        if not user_id:
            return jsonify({
                'success': False,
                'error': '必须提供user_id参数',
                'profile': {}
            }), 400
        
        # 获取用户兴趣画像
        profile = get_user_interest_profile(
            user_id=user_id,
            days=days
        )
        
        # 输出重要结果
        if profile:
            keywords = profile.get('interested_keywords', [])[:3]  # 显示前3个关键词
            print(f"📊 用户 {user_id} 兴趣: {keywords}")
        else:
            print(f"⚠️  用户 {user_id} 无兴趣画像数据")
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'profile': profile,
            'parameters': {
                'days': days
            }
        })
        
    except Exception as e:
        print(f"❌ 用户 {user_id} 兴趣画像失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'profile': {}
        }), 500

@app.route('/api/user-behavior-analysis', methods=['GET'])
def analyze_user_behavior_api():
    """
    分析用户浏览行为接口
    
    URL: GET /api/user-behavior-analysis?user_id=111&days=30
    返回: {"success": true, "analysis": {...}}
    """
    try:
        # 获取请求参数
        user_id = request.args.get('user_id', type=int)
        days = request.args.get('days', 30, type=int)
        
        # 验证参数
        if not user_id:
            return jsonify({
                'success': False,
                'error': '必须提供user_id参数',
                'analysis': {}
            }), 400
        
        # 分析用户行为
        analysis = analyze_user_behavior(
            user_id=user_id,
            days=days
        )
        
        # 输出重要结果
        if analysis:
            total_views = analysis.get('statistics', {}).get('total_views', 0)
            print(f"📈 用户 {user_id} 行为分析: {total_views} 条浏览记录")
        else:
            print(f"⚠️  用户 {user_id} 无行为数据")
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'analysis': analysis,
            'parameters': {
                'days': days
            }
        })
        
    except Exception as e:
        print(f"❌ 用户 {user_id} 行为分析失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'analysis': {}
        }), 500

@app.route('/api/behavior-recommendations/user/<int:user_id>', methods=['GET'])
def get_user_behavior_recommendations(user_id):
    """
    获取指定用户的行为推荐（RESTful风格）
    
    URL: GET /api/behavior-recommendations/user/111?top_n=5
    返回: {"success": true, "recommended_ids": [123, 456, 789], "count": 3}
    """
    try:
        top_n = request.args.get('top_n', 5, type=int)
        behavior_days = request.args.get('behavior_days', 30, type=int)
        news_pool_days = request.args.get('news_pool_days', 60, type=int)
        
        # 调用推荐算法
        recommended_ids = get_behavior_recommendations(
            user_id=user_id,
            top_n=top_n,
            behavior_days=behavior_days,
            news_pool_days=news_pool_days
        )
        
        # 输出重要结果
        if recommended_ids:
            print(f"✅ 用户 {user_id} RESTful推荐: {recommended_ids}")
        else:
            print(f"⚠️  用户 {user_id} RESTful推荐为空")
        
        return jsonify({
            'success': True,
            'user_id': user_id,
            'recommended_ids': recommended_ids,
            'count': len(recommended_ids),
            'parameters': {
                'top_n': top_n,
                'behavior_days': behavior_days,
                'news_pool_days': news_pool_days
            }
        })
        
    except Exception as e:
        print(f"❌ 用户 {user_id} RESTful推荐失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'recommended_ids': []
        }), 500

@app.route('/api/behavior-recommendations/session/<session_id>', methods=['GET'])
def get_session_behavior_recommendations(session_id):
    """
    获取指定会话的行为推荐（匿名用户）
    
    URL: GET /api/behavior-recommendations/session/test_session_123?top_n=5
    返回: {"success": true, "recommended_ids": [123, 456, 789], "count": 3}
    """
    try:
        top_n = request.args.get('top_n', 5, type=int)
        behavior_days = request.args.get('behavior_days', 30, type=int)
        news_pool_days = request.args.get('news_pool_days', 60, type=int)
        
        # 调用推荐算法
        recommended_ids = get_behavior_recommendations(
            session_id=session_id,
            top_n=top_n,
            behavior_days=behavior_days,
            news_pool_days=news_pool_days
        )
        
        # 输出重要结果
        if recommended_ids:
            print(f"✅ 会话 {session_id} 推荐: {recommended_ids}")
        else:
            print(f"⚠️  会话 {session_id} 推荐为空")
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'recommended_ids': recommended_ids,
            'count': len(recommended_ids),
            'parameters': {
                'top_n': top_n,
                'behavior_days': behavior_days,
                'news_pool_days': news_pool_days
            }
        })
        
    except Exception as e:
        print(f"❌ 会话 {session_id} 推荐失败: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'recommended_ids': []
        }), 500

@app.route('/api/behavior-api/status', methods=['GET'])
def behavior_api_status():
    """用户行为推荐API状态检查"""
    status = get_behavior_api_status()
    return jsonify(status)

@app.route('/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    print("启动用户行为推荐API服务...")
    print("接口列表:")
    print("  GET /api/behavior-recommendations?user_id=111&top_n=5")
    print("  GET /api/behavior-recommendations/details?user_id=111&top_n=5")
    print("  GET /api/behavior-recommendations/user/111?top_n=5")
    print("  GET /api/behavior-recommendations/session/test_session?top_n=5")
    print("  GET /api/user-interest-profile?user_id=111&days=30")
    print("  GET /api/user-behavior-analysis?user_id=111&days=30")
    print("  GET /api/behavior-api/status")
    print("  GET /health")
    print("服务地址: http://0.0.0.0:8082")
    
    # 使用不同的端口，避免与相似新闻API冲突
    app.run(host='0.0.0.0', port=8082, debug=False)