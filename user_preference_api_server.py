# """
# 用户偏好推荐API服务器
# 基于Flask的HTTP API服务器，提供用户偏好推荐接口
# 运行在端口8083，与其他API服务器区分
# """

# import logging
# from flask import Flask, request, jsonify
# from user_preference_api_simple import (
#     get_preference_recommendations,
#     get_preference_recommendations_details,
#     get_preference_api_status,
#     reset_global_preference_api
# )

# # 配置日志
# logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
# logger = logging.getLogger(__name__)

# # 创建Flask应用
# app = Flask(__name__)

# @app.route('/health', methods=['GET'])
# def health_check():
#     """健康检查接口"""
#     return jsonify({
#         'status': 'healthy',
#         'service': 'user_preference_recommendation_api',
#         'version': '1.0.0'
#     })

# @app.route('/api/preference-api/status', methods=['GET'])
# def get_api_status():
#     """获取API服务状态"""
#     try:
#         status = get_preference_api_status()
#         return jsonify(status)
#     except Exception as e:
#         logger.error(f"获取API状态失败: {e}")
#         return jsonify({'status': 'error', 'message': str(e)}), 500

# @app.route('/api/preference-recommendations', methods=['GET'])
# def get_preference_recommendations_api():
#     """
#     根据用户偏好获取推荐新闻ID列表
    
#     查询参数:
#         keywords: 关键词，多个用逗号分隔，如 "科技,创新,AI"
#         tags: 标签，多个用逗号分隔，如 "前沿,技术"
#         category_ids: 分类ID，多个用逗号分隔，如 "1,2,3"
#         top_n: 推荐数量，默认5
#         exclude_recent_days: 排除最近几天的新闻，默认0
#         min_similarity_threshold: 最低相似度阈值，默认0.1
#     """
#     try:
#         # 解析查询参数
#         keywords_str = request.args.get('keywords', '')
#         tags_str = request.args.get('tags', '')
#         category_ids_str = request.args.get('category_ids', '')
#         top_n = request.args.get('top_n', 5, type=int)
#         exclude_recent_days = request.args.get('exclude_recent_days', 0, type=int)
#         min_similarity_threshold = request.args.get('min_similarity_threshold', 0.1, type=float)
        
#         # 处理关键词列表
#         keywords = [kw.strip() for kw in keywords_str.split(',') if kw.strip()] if keywords_str else None
#         tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()] if tags_str else None
#         category_ids = [int(cid.strip()) for cid in category_ids_str.split(',') if cid.strip()] if category_ids_str else None
        
#         # 验证输入
#         if not keywords and not tags:
#             return jsonify({
#                 'success': False,
#                 'error': '必须提供keywords或tags参数',
#                 'recommended_ids': []
#             }), 400
        
#         logger.info(f"获取用户偏好推荐: keywords={keywords}, tags={tags}, top_n={top_n}")
        
#         # 调用推荐函数
#         recommended_ids = get_preference_recommendations(
#             keywords=keywords,
#             tags=tags,
#             category_ids=category_ids,
#             top_n=top_n,
#             exclude_recent_days=exclude_recent_days,
#             min_similarity_threshold=min_similarity_threshold
#         )
        
#         return jsonify({
#             'success': True,
#             'keywords': keywords,
#             'tags': tags,
#             'category_ids': category_ids,
#             'recommended_ids': recommended_ids,
#             'count': len(recommended_ids),
#             'parameters': {
#                 'top_n': top_n,
#                 'exclude_recent_days': exclude_recent_days,
#                 'min_similarity_threshold': min_similarity_threshold
#             }
#         })
        
#     except Exception as e:
#         logger.error(f"用户偏好推荐失败: {e}")
#         return jsonify({
#             'success': False,
#             'error': str(e),
#             'recommended_ids': []
#         }), 500

# @app.route('/api/preference-recommendations/details', methods=['GET'])
# def get_preference_recommendations_details_api():
#     """
#     根据用户偏好获取推荐新闻详细信息
    
#     查询参数同 /api/preference-recommendations
#     """
#     try:
#         # 解析查询参数
#         keywords_str = request.args.get('keywords', '')
#         tags_str = request.args.get('tags', '')
#         category_ids_str = request.args.get('category_ids', '')
#         top_n = request.args.get('top_n', 5, type=int)
#         exclude_recent_days = request.args.get('exclude_recent_days', 0, type=int)
#         min_similarity_threshold = request.args.get('min_similarity_threshold', 0.1, type=float)
        
#         # 处理参数列表
#         keywords = [kw.strip() for kw in keywords_str.split(',') if kw.strip()] if keywords_str else None
#         tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()] if tags_str else None
#         category_ids = [int(cid.strip()) for cid in category_ids_str.split(',') if cid.strip()] if category_ids_str else None
        
#         # 验证输入
#         if not keywords and not tags:
#             return jsonify({
#                 'success': False,
#                 'error': '必须提供keywords或tags参数',
#                 'recommendations': []
#             }), 400
        
#         logger.info(f"获取用户偏好推荐详情: keywords={keywords}, tags={tags}, top_n={top_n}")
        
#         # 调用推荐函数
#         recommendations = get_preference_recommendations_details(
#             keywords=keywords,
#             tags=tags,
#             category_ids=category_ids,
#             top_n=top_n,
#             exclude_recent_days=exclude_recent_days,
#             min_similarity_threshold=min_similarity_threshold
#         )
        
#         return jsonify({
#             'success': True,
#             'keywords': keywords,
#             'tags': tags,
#             'category_ids': category_ids,
#             'recommendations': recommendations,
#             'count': len(recommendations),
#             'parameters': {
#                 'top_n': top_n,
#                 'exclude_recent_days': exclude_recent_days,
#                 'min_similarity_threshold': min_similarity_threshold
#             }
#         })
        
#     except Exception as e:
#         logger.error(f"获取用户偏好推荐详情失败: {e}")
#         return jsonify({
#             'success': False,
#             'error': str(e),
#             'recommendations': []
#         }), 500

# @app.route('/api/preference-recommendations/reset', methods=['POST'])
# def reset_api():
#     """重置API实例（重新加载数据）"""
#     try:
#         reset_global_preference_api()
#         return jsonify({
#             'success': True,
#             'message': 'API实例已重置，下次调用将重新初始化'
#         })
#     except Exception as e:
#         logger.error(f"重置API失败: {e}")
#         return jsonify({
#             'success': False,
#             'error': str(e)
#         }), 500

# @app.errorhandler(404)
# def not_found_error(error):
#     """404错误处理"""
#     return jsonify({
#         'success': False,
#         'error': 'API端点不存在',
#         'message': '请检查API路径是否正确'
#     }), 404

# @app.errorhandler(500)
# def internal_error(error):
#     """500错误处理"""
#     return jsonify({
#         'success': False,
#         'error': '服务器内部错误',
#         'message': '请稍后重试或联系管理员'
#     }), 500

# if __name__ == '__main__':
#     print("启动用户偏好推荐API服务...")
#     print("接口列表:")
#     print("  GET  /health                                   - 健康检查")
#     print("  GET  /api/preference-api/status                - API状态")
#     print("  GET  /api/preference-recommendations           - 获取推荐ID列表")
#     print("  GET  /api/preference-recommendations/details   - 获取推荐详情")
#     print("  POST /api/preference-recommendations/reset     - 重置API实例")
#     print()
#     print("参数说明:")
#     print("  keywords: 关键词，逗号分隔，如 '科技,创新,AI'")
#     print("  tags: 标签，逗号分隔，如 '前沿,技术'")
#     print("  category_ids: 分类ID，逗号分隔，如 '1,2,3'")
#     print("  top_n: 推荐数量，默认5")
#     print("  exclude_recent_days: 排除最近几天，默认0")
#     print("  min_similarity_threshold: 最低相似度，默认0.1")
#     print()
#     print("示例请求:")
#     print("  GET /api/preference-recommendations?keywords=科技,AI&tags=前沿&top_n=5")
#     print()
#     print("服务地址: http://0.0.0.0:8083")
    
#     # 允许外部访问，端口8083
#     app.run(host='0.0.0.0', port=8083, debug=False)
