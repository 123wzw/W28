import json
import sys
sys.path.insert(0, '.')

from src import DocumentQA


SAMPLE_CONTRACT = """
劳动合同

甲方（用人单位）：某某科技有限公司
法定代表人：李四
地址：北京市海淀区中关村大街1号

乙方（劳动者）：张三
身份证号：110101199001011234
住址：北京市朝阳区某某小区

根据《中华人民共和国劳动法》、《中华人民共和国劳动合同法》等法律法规的规定，甲乙双方本着平等自愿、协商一致的原则，签订本合同。

第一条 合同期限
1.1 本合同为固定期限劳动合同。
1.2 合同期限自2024年1月1日起至2026年12月31日止，共计3年。
1.3 试用期为3个月，自2024年1月1日起至2024年3月31日止。
1.4 试用期内，乙方被证明不符合录用条件的，甲方有权解除本合同。

第二条 工作内容和工作地点
2.1 乙方同意在甲方技术部门担任软件工程师职务。
2.2 乙方的主要工作职责包括：
    （1）参与公司软件产品的设计、开发和维护工作；
    （2）按照项目计划完成分配的开发任务；
    （3）参与代码审查和技术文档编写；
    （4）协助解决产品运行过程中的技术问题；
    （5）完成领导交办的其他工作任务。
2.3 工作地点为北京市海淀区中关村大街1号。
2.4 甲方根据工作需要，经与乙方协商一致，可以调整乙方的工作岗位和工作地点。

第三条 工作时间和休息休假
3.1 甲方实行标准工时制度，乙方每日工作时间不超过8小时，每周工作时间不超过40小时。
3.2 甲方因工作需要安排乙方延长工作时间的，应当按照国家规定支付加班工资或者安排补休。
3.3 乙方享有国家规定的法定节假日、带薪年休假、婚假、产假、丧假等假期。
3.4 乙方请假应当按照甲方的规章制度办理审批手续。

第四条 劳动报酬
4.1 乙方的月工资为人民币15000元（税前）。
4.2 工资构成包括：基本工资10000元，岗位工资3000元，绩效工资2000元。
4.3 甲方每月10日以银行转账方式支付乙方上月工资。
4.4 甲方根据公司经营状况和乙方的工作表现，有权调整乙方的工资待遇，但不得低于当地最低工资标准。
4.5 乙方加班工资的计算基数为月基本工资。

第五条 社会保险和福利待遇
5.1 甲方按照国家和北京市的有关规定为乙方缴纳基本养老保险、基本医疗保险、失业保险、工伤保险和生育保险。
5.2 乙方个人应缴纳的社会保险费由甲方从乙方工资中代扣代缴。
5.3 乙方患病或非因工负伤的医疗待遇按照国家和北京市的有关规定执行。
5.4 乙方患职业病或因工负伤的待遇按照国家和北京市的有关规定执行。
5.5 甲方为乙方提供以下福利待遇：
    （1）每年一次的健康体检；
    （2）节日慰问金；
    （3）年度旅游补贴；
    （4）培训学习机会。

第六条 劳动保护和工作条件
6.1 甲方为乙方提供符合国家规定的劳动安全卫生条件和必要的劳动保护用品。
6.2 甲方建立健全劳动安全卫生制度，严格执行国家劳动安全卫生规程和标准。
6.3 甲方对乙方进行劳动安全卫生教育，防止劳动过程中的事故，减少职业危害。
6.4 乙方在劳动过程中必须严格遵守安全操作规程。
6.5 乙方对甲方管理人员违章指挥、强令冒险作业，有权拒绝执行。

第七条 劳动纪律
7.1 乙方应当遵守国家的法律法规，遵守甲方依法制定的各项规章制度。
7.2 乙方应当服从甲方的工作安排和管理，按时完成工作任务。
7.3 乙方应当爱护甲方的财产，保守甲方的商业秘密。
7.4 乙方违反劳动纪律的，甲方可以依据规章制度给予相应的处理，直至解除本合同。

第八条 合同的变更、解除和终止
8.1 甲乙双方协商一致，可以变更本合同的内容。变更本合同应当采用书面形式。
8.2 甲乙双方协商一致，可以解除本合同。
8.3 乙方提前三十日以书面形式通知甲方，可以解除本合同。乙方在试用期内提前三日通知甲方，可以解除本合同。
8.4 甲方有下列情形之一的，乙方可以解除本合同：
    （1）未按照本合同约定提供劳动保护或者劳动条件的；
    （2）未及时足额支付劳动报酬的；
    （3）未依法为乙方缴纳社会保险费的；
    （4）甲方的规章制度违反法律法规的规定，损害乙方权益的；
    （5）因《劳动合同法》第二十六条第一款规定的情形致使本合同无效的；
    （6）法律、行政法规规定乙方可以解除劳动合同的其他情形。
8.5 乙方有下列情形之一的，甲方可以解除本合同：
    （1）在试用期间被证明不符合录用条件的；
    （2）严重违反甲方的规章制度的；
    （3）严重失职、营私舞弊，给甲方造成重大损害的；
    （4）乙方同时与其他用人单位建立劳动关系，对完成本单位的工作任务造成严重影响，或者经甲方提出，拒不改正的；
    （5）因《劳动合同法》第二十六条第一款第一项规定的情形致使本合同无效的；
    （6）被依法追究刑事责任的。
8.6 有下列情形之一的，本合同终止：
    （1）本合同期满的；
    （2）乙方开始依法享受基本养老保险待遇的；
    （3）乙方死亡，或者被人民法院宣告死亡或者宣告失踪的；
    （4）甲方被依法宣告破产的；
    （5）甲方被吊销营业执照、责令关闭、撤销或者甲方决定提前解散的；
    （6）法律、行政法规规定的其他情形。

第九条 经济补偿
9.1 符合《劳动合同法》第四十六条规定情形的，甲方应当向乙方支付经济补偿。
9.2 经济补偿按照乙方在甲方工作的年限，每满一年支付一个月工资的标准向乙方支付。六个月以上不满一年的，按一年计算；不满六个月的，向乙方支付半个月工资的经济补偿。
9.3 乙方月工资高于甲方所在直辖市、设区的市级人民政府公布的本地区上年度职工月平均工资三倍的，向其支付经济补偿的标准按职工月平均工资三倍的数额支付，向其支付经济补偿的年限最高不超过十二年。
9.4 本条所称月工资是指乙方在劳动合同解除或者终止前十二个月的平均工资。

第十条 违约责任
10.1 任何一方违反本合同的约定，应当承担违约责任。
10.2 乙方违反本合同约定解除劳动合同，或者违反本合同约定的保密义务或者竞业限制，给甲方造成损失的，应当承担赔偿责任。
10.3 甲方违反本合同约定解除或者终止劳动合同的，应当依照《劳动合同法》第四十八条、第八十七条的规定支付赔偿金。

第十一条 争议处理
11.1 甲乙双方因履行本合同发生劳动争议，应当协商解决；协商不成的，可以向甲方劳动争议调解委员会申请调解；调解不成的，可以向劳动争议仲裁委员会申请仲裁。
11.2 当事人一方也可以直接向劳动争议仲裁委员会申请仲裁。对仲裁裁决不服的，可以向人民法院提起诉讼。

第十二条 其他事项
12.1 本合同未尽事宜，按照国家和北京市的有关规定执行。
12.2 本合同一式两份，甲乙双方各执一份，具有同等法律效力。
12.3 本合同自甲乙双方签字或者盖章之日起生效。

甲方（盖章）：某某科技有限公司
法定代表人（签字）：李四
日期：2024年1月1日

乙方（签字）：张三
日期：2024年1月1日
"""


def test_exact_match_location():
    print("=" * 60)
    print("测试1: 精确定位高亮文本")
    print("=" * 60)

    qa = DocumentQA()

    highlight_text = "试用期为3个月，自2024年1月1日起至2024年3月31日止。"
    question = "这个试用期约定合法吗？"

    print(f"高亮文本: {highlight_text}")
    print(f"问题: {question}\n")

    match = qa.locate_highlight(SAMPLE_CONTRACT, highlight_text)
    if match:
        print(f"✓ 定位成功!")
        print(f"  位置: {match.start_pos}-{match.end_pos}")
        print(f"  匹配相似度: {match.similarity}")
        print(f"  匹配文本: {match.matched_text[:50]}...")
    else:
        print("✗ 定位失败")

    print()


def test_fuzzy_match_location():
    print("=" * 60)
    print("测试2: 模糊匹配（文本略有差异）")
    print("=" * 60)

    qa = DocumentQA()

    highlight_text = "试用期三个月，从2024年1月到2024年3月底"
    question = "这个试用期是不是太长了？"

    print(f"高亮文本: {highlight_text}")
    print(f"问题: {question}\n")

    match = qa.locate_highlight(SAMPLE_CONTRACT, highlight_text)
    if match:
        print(f"✓ 模糊匹配成功!")
        print(f"  位置: {match.start_pos}-{match.end_pos}")
        print(f"  匹配相似度: {match.similarity}")
        print(f"  匹配文本: {match.matched_text[:80]}...")
    else:
        print("✗ 模糊匹配失败")

    print()


def test_context_extraction():
    print("=" * 60)
    print("测试3: 上下文提取")
    print("=" * 60)

    qa = DocumentQA(
        context_chars_before=200,
        context_chars_after=200,
        max_context_length=1000
    )

    highlight_text = "乙方的月工资为人民币15000元（税前）。"
    match = qa.locate_highlight(SAMPLE_CONTRACT, highlight_text)

    if match:
        context = qa.extract_context(SAMPLE_CONTRACT, match)
        print(f"✓ 上下文提取成功!")
        print(f"  上下文位置: {context.start_pos}-{context.end_pos}")
        print(f"  上下文长度: {len(context.text)} 字符")
        print(f"  高亮在上下文中的位置: {context.highlight_start}-{context.highlight_end}")
        print(f"\n上下文内容（「」中为高亮）：")

        display_text = context.text[:context.highlight_start]
        display_text += "「" + context.text[context.highlight_start:context.highlight_end] + "」"
        display_text += context.text[context.highlight_end:]
        print(display_text)
    else:
        print("✗ 定位失败，无法提取上下文")

    print()


def test_qa_without_llm():
    print("=" * 60)
    print("测试4: 问答功能（无LLM模式）")
    print("=" * 60)

    qa = DocumentQA()

    test_cases = [
        {
            "highlight": "乙方的月工资为人民币15000元（税前）。",
            "question": "这个工资有什么风险？"
        },
        {
            "highlight": "乙方提前三十日以书面形式通知甲方，可以解除本合同。",
            "question": "这条规定对我有什么影响？"
        },
        {
            "highlight": "试用期为3个月，自2024年1月1日起至2024年3月31日止。",
            "question": "这个试用期需要注意什么？"
        }
    ]

    for i, case in enumerate(test_cases):
        print(f"\n测试用例 {i + 1}:")
        print(f"  高亮: {case['highlight']}")
        print(f"  问题: {case['question']}")

        result = qa.answer_question_without_llm(
            SAMPLE_CONTRACT,
            case['highlight'],
            case['question']
        )

        if result['success']:
            print(f"  ✓ 回答生成成功!")
            print(f"  位置: {result['highlight_info']['start_position']}-{result['highlight_info']['end_position']}")
            print(f"  回答摘要: {result['answer'][:150]}...")
        else:
            print(f"  ✗ 失败: {result.get('error', '未知错误')}")

    print()


def test_edge_cases():
    print("=" * 60)
    print("测试5: 边界情况处理")
    print("=" * 60)

    qa = DocumentQA()

    print("测试空高亮文本:")
    result = qa.answer_question_without_llm(SAMPLE_CONTRACT, "", "这个条款合法吗？")
    print(f"  结果: {result.get('error_code', 'NO_ERROR')}")

    print("\n测试不存在的高亮文本:")
    result = qa.answer_question_without_llm(SAMPLE_CONTRACT, "这是一段不存在的文本", "这个条款合法吗？")
    print(f"  结果: {result.get('error_code', 'NO_ERROR')}")

    print("\n测试高亮文本太短:")
    result = qa.answer_question_without_llm(SAMPLE_CONTRACT, "工资", "这个条款合法吗？")
    print(f"  结果: {'部分匹配' if result['success'] else result.get('error_code', 'ERROR')}")

    print()


def test_api_format():
    print("=" * 60)
    print("测试6: API请求格式示例")
    print("=" * 60)

    print("POST /api/qa 请求格式:")
    api_request = {
        "full_text": "完整的合同文本...",
        "highlight_text": "用户高亮的文本片段",
        "question": "用户的问题",
        "use_llm": True
    }
    print(json.dumps(api_request, ensure_ascii=False, indent=2))

    print("\nPOST /api/qa/upload 请求格式 (multipart/form-data):")
    print("  file: 合同PDF文件")
    print("  highlight_text: 用户高亮的文本片段")
    print("  question: 用户的问题")
    print("  use_llm: true/false")

    print("\n成功响应示例:")
    sample_response = {
        "success": True,
        "answer": "这是模型的回答...",
        "highlight_info": {
            "original_text": "用户高亮的文本",
            "matched_text": "实际匹配的文本",
            "start_position": 1234,
            "end_position": 1300,
            "similarity": 0.95
        },
        "context_info": {
            "context_start": 1000,
            "context_end": 1600,
            "context_length": 600
        },
        "timestamp": "2024-01-01T12:00:00"
    }
    print(json.dumps(sample_response, ensure_ascii=False, indent=2))

    print()


if __name__ == "__main__":
    try:
        test_exact_match_location()
        test_fuzzy_match_location()
        test_context_extraction()
        test_qa_without_llm()
        test_edge_cases()
        test_api_format()

        print("=" * 60)
        print("所有测试完成!")
        print("=" * 60)
    except Exception as e:
        print(f"测试出错: {e}")
        import traceback
        traceback.print_exc()
