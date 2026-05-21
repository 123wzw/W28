from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import os
from datetime import datetime

from config import Config
from src import PDFExtractor, ContractReviewer, DocumentQA

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = Config.MAX_FILE_SIZE

pdf_extractor = PDFExtractor()
contract_reviewer = ContractReviewer(
    max_chunk_size=Config.MAX_CHUNK_SIZE,
    chunk_overlap=Config.CHUNK_OVERLAP,
    use_llm_for_summary=Config.USE_LLM_FOR_SUMMARY,
    long_text_threshold=Config.LONG_TEXT_THRESHOLD
)
document_qa = DocumentQA(
    context_chars_before=Config.MAX_SUMMARY_CONTEXT_LENGTH // 3,
    context_chars_after=Config.MAX_SUMMARY_CONTEXT_LENGTH // 3,
    max_context_length=Config.MAX_SUMMARY_CONTEXT_LENGTH
)


def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'contract-review-service'
    }), 200


@app.route('/api/review', methods=['POST'])
def review_contract():
    try:
        if 'file' not in request.files:
            return jsonify({
                'error': '未上传文件',
                'code': 'NO_FILE'
            }), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({
                'error': '文件名为空',
                'code': 'EMPTY_FILENAME'
            }), 400

        if not allowed_file(file.filename):
            return jsonify({
                'error': '不支持的文件格式，仅支持 PDF 文件',
                'code': 'UNSUPPORTED_FORMAT'
            }), 400

        use_llm = request.form.get('use_llm', 'true').lower() == 'true'

        text = pdf_extractor.extract_text(file)

        if not text:
            return jsonify({
                'error': '无法从 PDF 中提取文本，请确认 PDF 包含可识别的文本内容',
                'code': 'TEXT_EXTRACTION_FAILED'
            }), 400

        result = contract_reviewer.review_contract(text, use_llm=use_llm)

        response = {
            'success': True,
            'filename': secure_filename(file.filename),
            'text_length': len(text),
            'review_result': result,
            'timestamp': datetime.now().isoformat()
        }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({
            'error': str(e),
            'code': 'INTERNAL_ERROR'
        }), 500


@app.route('/api/clauses', methods=['GET'])
def get_key_clauses():
    clauses = []
    for clause in ContractReviewer.KEY_CLAUSES:
        clauses.append({
            'name': clause['name'],
            'description': clause['description'],
            'keywords': clause['keywords']
        })

    return jsonify({
        'key_clauses': clauses,
        'total_count': len(clauses)
    }), 200


@app.route('/api/qa', methods=['POST'])
def qa_endpoint():
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'error': '请求体为空',
                'code': 'EMPTY_REQUEST'
            }), 400

        full_text = data.get('full_text', '')
        highlight_text = data.get('highlight_text', '')
        question = data.get('question', '')
        use_llm = data.get('use_llm', True)

        if not full_text:
            return jsonify({
                'success': False,
                'error': '缺少完整文档文本 (full_text)',
                'code': 'MISSING_FULL_TEXT'
            }), 400

        if not highlight_text:
            return jsonify({
                'success': False,
                'error': '缺少高亮文本 (highlight_text)',
                'code': 'MISSING_HIGHLIGHT'
            }), 400

        if not question:
            return jsonify({
                'success': False,
                'error': '缺少问题 (question)',
                'code': 'MISSING_QUESTION'
            }), 400

        if use_llm:
            result = document_qa.answer_question(full_text, highlight_text, question)
        else:
            result = document_qa.answer_question_without_llm(full_text, highlight_text, question)

        if not result.get('success'):
            return jsonify(result), 400

        result['timestamp'] = datetime.now().isoformat()
        return jsonify(result), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'code': 'INTERNAL_ERROR'
        }), 500


@app.route('/api/qa/upload', methods=['POST'])
def qa_with_upload():
    try:
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': '未上传文件',
                'code': 'NO_FILE'
            }), 400

        file = request.files['file']
        highlight_text = request.form.get('highlight_text', '')
        question = request.form.get('question', '')
        use_llm = request.form.get('use_llm', 'true').lower() == 'true'

        if file.filename == '':
            return jsonify({
                'success': False,
                'error': '文件名为空',
                'code': 'EMPTY_FILENAME'
            }), 400

        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': '不支持的文件格式，仅支持 PDF 文件',
                'code': 'UNSUPPORTED_FORMAT'
            }), 400

        if not highlight_text:
            return jsonify({
                'success': False,
                'error': '缺少高亮文本 (highlight_text)',
                'code': 'MISSING_HIGHLIGHT'
            }), 400

        if not question:
            return jsonify({
                'success': False,
                'error': '缺少问题 (question)',
                'code': 'MISSING_QUESTION'
            }), 400

        full_text = pdf_extractor.extract_text(file)
        if not full_text:
            return jsonify({
                'success': False,
                'error': '无法从 PDF 中提取文本',
                'code': 'TEXT_EXTRACTION_FAILED'
            }), 400

        if use_llm:
            result = document_qa.answer_question(full_text, highlight_text, question)
        else:
            result = document_qa.answer_question_without_llm(full_text, highlight_text, question)

        if not result.get('success'):
            return jsonify(result), 400

        result['filename'] = secure_filename(file.filename)
        result['text_length'] = len(full_text)
        result['timestamp'] = datetime.now().isoformat()
        return jsonify(result), 200

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'code': 'INTERNAL_ERROR'
        }), 500


@app.errorhandler(413)
def too_large(e):
    return jsonify({
        'error': f'文件过大，最大支持 {Config.MAX_FILE_SIZE // 1024 // 1024}MB',
        'code': 'FILE_TOO_LARGE'
    }), 413


@app.errorhandler(404)
def not_found(e):
    return jsonify({
        'error': '接口不存在',
        'code': 'NOT_FOUND'
    }), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify({
        'error': '请求方法不允许',
        'code': 'METHOD_NOT_ALLOWED'
    }), 405


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=Config.FLASK_PORT,
        debug=Config.FLASK_ENV == 'development'
    )
