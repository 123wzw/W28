import requests
import json


BASE_URL = "http://localhost:5000"


def test_health():
    print("=== 测试健康检查接口 ===")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    except Exception as e:
        print(f"请求失败: {e}")
    print()


def test_get_clauses():
    print("=== 测试获取关键条款接口 ===")
    try:
        response = requests.get(f"{BASE_URL}/api/clauses")
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    except Exception as e:
        print(f"请求失败: {e}")
    print()


def test_review_contract(pdf_path, use_llm=True):
    print(f"=== 测试合同审查接口 (use_llm={use_llm}) ===")
    try:
        with open(pdf_path, 'rb') as f:
            files = {'file': ('contract.pdf', f, 'application/pdf')}
            data = {'use_llm': str(use_llm).lower()}
            response = requests.post(
                f"{BASE_URL}/api/review",
                files=files,
                data=data
            )
            print(f"状态码: {response.status_code}")
            result = response.json()
            print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
    except FileNotFoundError:
        print(f"错误: 找不到文件 {pdf_path}")
    except Exception as e:
        print(f"请求失败: {e}")
    print()


def test_review_with_text():
    print("=== 测试纯文本审查 (直接调用审查逻辑) ===")
    sample_contract = """
劳动合同

甲方（用人单位）：某某科技有限公司
乙方（劳动者）：张三

一、合同期限
本合同为固定期限劳动合同，期限自2024年1月1日起至2026年12月31日止。
试用期为3个月，自2024年1月1日起至2024年3月31日止。

二、工作内容和工作地点
乙方同意在技术部门担任软件工程师职务。
工作地点为北京市朝阳区。

三、劳动报酬
乙方月工资为人民币15000元。
每月10日发放上月工资。

四、工作时间和休息休假
实行标准工时制，每日工作8小时，每周工作40小时。
乙方享有国家规定的法定节假日和年休假。

五、社会保险
甲方按照国家和地方有关规定为乙方缴纳社会保险。

六、劳动保护和工作条件
甲方为乙方提供符合国家规定的劳动安全卫生条件。

七、合同的解除和终止
双方协商一致，可以解除本合同。
乙方提前三十日以书面形式通知甲方，可以解除本合同。

八、其他
本合同一式两份，甲乙双方各执一份。

甲方（盖章）：某某科技有限公司
乙方（签字）：张三
日期：2024年1月1日
    """

    try:
        from src import ContractReviewer
        reviewer = ContractReviewer()
        result = reviewer.review_contract(sample_contract, use_llm=False)
        print(f"审查结果: {json.dumps(result, ensure_ascii=False, indent=2)}")
    except Exception as e:
        print(f"审查失败: {e}")
    print()


if __name__ == "__main__":
    print("劳动合同审查服务 API 测试工具")
    print("=" * 50)
    print()

    test_health()
    test_get_clauses()
    test_review_with_text()

    print("提示: 如果你有 PDF 文件，可以调用 test_review_contract('文件路径') 进行测试")
    print("例如: test_review_contract('contract.pdf', use_llm=False)")
