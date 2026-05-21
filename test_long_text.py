import json
import sys
sys.path.insert(0, '.')

from src import ContractReviewer, TextChunker, TextSummarizer


def generate_long_contract(base_text: str, repeat: int = 10) -> str:
    filler_text = """
补充条款

本合同未尽事宜，按照国家和地方有关规定执行。
本合同一式两份，甲乙双方各执一份，具有同等法律效力。
本合同自双方签字盖章之日起生效。

变更记录：
1. 2024年1月15日：修改试用期条款，延长至6个月
2. 2024年3月20日：调整薪资结构，增加绩效奖金比例
3. 2024年6月1日：更新工作地点，新增上海分公司
4. 2024年9月10日：补充保密条款，增加竞业限制约定
5. 2024年12月1日：调整工作时间，实行弹性工作制

附录A：员工手册摘要
一、考勤制度
1. 工作时间：周一至周五，上午9:00-下午6:00
2. 迟到早退：每月累计不超过3次，每次不超过10分钟
3. 请假制度：事假需提前3天申请，病假需提供医院证明

二、绩效评估
1. 评估周期：每季度一次
2. 评估内容：工作业绩、工作态度、团队协作
3. 评估结果：优秀、良好、合格、待改进

三、培训与发展
1. 新员工培训：为期1个月的入职培训
2. 技能培训：根据岗位需求提供专业培训
3. 晋升通道：技术序列和管理序列双通道

附录B：薪酬福利细则
一、工资构成
1. 基本工资：占总薪酬的70%
2. 绩效奖金：占总薪酬的20%，根据季度绩效评估发放
3. 年终奖金：根据公司业绩和个人表现发放

二、福利待遇
1. 五险一金：按照国家规定缴纳
2. 带薪年假：工作满1年享受5天年假
3. 节日福利：春节、中秋节等节日发放慰问金
4. 健康体检：每年一次免费体检

附录C：知识产权约定
1. 乙方在任职期间所完成的与甲方业务相关的发明创造、作品等，知识产权归甲方所有
2. 乙方不得擅自使用或向第三方披露甲方的商业秘密和技术信息
3. 本约定在合同终止后三年内仍然有效

附录D：劳动争议处理
1. 甲乙双方因履行本合同发生劳动争议，应首先协商解决
2. 协商不成的，可以向甲方所在地劳动争议仲裁委员会申请仲裁
3. 对仲裁裁决不服的，可以向人民法院提起诉讼

"""

    long_text = base_text + "\n\n"
    for i in range(repeat):
        long_text += f"\n\n=== 第 {i + 1} 部分扩展内容 ===\n"
        long_text += filler_text
        long_text += f"\n\n章节 {i + 1} 备注：本部分内容为合同的补充说明，与主合同具有同等法律效力。\n"

    return long_text


def test_short_text():
    print("=" * 60)
    print("测试1: 短文本处理（无需分块）")
    print("=" * 60)

    short_contract = """
劳动合同

甲方：某某科技有限公司
乙方：张三

一、合同期限
本合同自2024年1月1日起至2026年12月31日止。

二、工作内容
乙方担任软件工程师职务，工作地点为北京市。

三、劳动报酬
月工资15000元，每月10日发放。

四、社会保险
甲方按照国家规定为乙方缴纳社会保险。

五、合同解除
双方协商一致可以解除合同。

甲方签字：__________  乙方签字：__________
日期：2024年1月1日
    """

    print(f"文本长度: {len(short_contract)} 字符")
    print(f"阈值: {reviewer.long_text_threshold} 字符")
    print(f"是否触发分块: {len(short_contract) > reviewer.long_text_threshold}")

    result = reviewer.review_contract(short_contract, use_llm=False)
    print(f"\n审查结果:")
    print(f"  审查方法: {result['review_method']}")
    print(f"  是否长文本: {result['processing_info']['is_long_text']}")
    print(f"  缺失条款数: {result['missing_clauses_count']}")
    print(f"  缺失条款: {[c['clause_name'] for c in result['missing_clauses']]}")
    print()


def test_long_text_chunking():
    print("=" * 60)
    print("测试2: 长文本分块功能")
    print("=" * 60)

    base_contract = """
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

    long_contract = generate_long_contract(base_contract, repeat=15)
    print(f"生成的长合同长度: {len(long_contract)} 字符")
    print(f"阈值: {reviewer.long_text_threshold} 字符")
    print(f"是否触发分块: {len(long_contract) > reviewer.long_text_threshold}")

    chunks = chunker.chunk_text(long_contract)
    stats = chunker.get_chunk_stats(chunks)
    print(f"\n分块统计:")
    print(f"  总分块数: {stats['total_chunks']}")
    print(f"  平均词数: {stats['avg_word_count']}")
    print(f"  最大词数: {stats['max_word_count']}")
    print(f"  识别的章节: {stats['sections'][:5]}...")

    print(f"\n前3个分块信息:")
    for i, chunk in enumerate(chunks[:3]):
        print(f"  块 {i}: 长度={len(chunk.content)}, 章节={chunk.section_title}, 词数={chunk.word_count}")

    print()
    return long_contract


def test_long_text_summarization(long_contract: str):
    print("=" * 60)
    print("测试3: 长文本摘要功能")
    print("=" * 60)

    chunks = chunker.chunk_text(long_contract)

    summaries, processing_stats = summarizer.summarize_chunks(
        chunks,
        ContractReviewer.KEY_CLAUSES
    )

    print(f"摘要统计:")
    print(f"  总块数: {processing_stats['total_chunks']}")
    print(f"  已摘要块数: {processing_stats['summarized_chunks']}")
    print(f"  找到的条款数: {processing_stats['found_clause_count']}/10")
    print(f"  条款存在情况:")
    for clause, present in processing_stats['clause_presence'].items():
        status = "✓ 找到" if present else "✗ 未找到"
        print(f"    {clause}: {status}")

    global_summary = summarizer.generate_global_summary(
        summaries,
        ContractReviewer.KEY_CLAUSES
    )
    print(f"\n全局摘要:\n{global_summary}")
    print()

    return summaries, processing_stats


def test_long_text_review(long_contract: str):
    print("=" * 60)
    print("测试4: 长文本完整审查流程")
    print("=" * 60)

    print(f"合同长度: {len(long_contract)} 字符")
    print("正在审查（关键词模式）...")

    result = reviewer.review_contract(long_contract, use_llm=False)

    print(f"\n审查结果:")
    print(f"  审查方法: {result['review_method']}")
    print(f"  是否长文本: {result['processing_info']['is_long_text']}")
    print(f"  总分块数: {result['processing_info']['total_chunks']}")
    print(f"  缺失条款数: {result['missing_clauses_count']}")

    if result['missing_clauses']:
        print(f"\n缺失条款列表:")
        for c in result['missing_clauses']:
            print(f"  - {c['clause_name']} (检测方法: {c.get('detection_method', 'unknown')})")
            print(f"    说明: {c['description']}")
            print(f"    建议: {c['suggestion'][:100]}...")
            print()

    print(f"全局摘要:\n{result['processing_info']['global_summary']}")
    print()


if __name__ == "__main__":
    reviewer = ContractReviewer(
        max_chunk_size=4000,
        chunk_overlap=200,
        use_llm_for_summary=False,
        long_text_threshold=8000
    )

    chunker = TextChunker(
        max_chunk_size=4000,
        chunk_overlap=200,
        preserve_sections=True
    )

    summarizer = TextSummarizer(
        use_llm_for_summary=False
    )

    try:
        test_short_text()
        long_contract = test_long_text_chunking()
        test_long_text_summarization(long_contract)
        test_long_text_review(long_contract)

        print("=" * 60)
        print("所有测试完成！")
        print("=" * 60)
    except Exception as e:
        print(f"测试出错: {e}")
        import traceback
        traceback.print_exc()
