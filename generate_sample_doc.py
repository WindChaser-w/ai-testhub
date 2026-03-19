from docx import Document

def create_sample_doc():
    doc = Document()
    doc.add_heading('电商平台购物车系统需求规格说明书', 0)

    doc.add_heading('1. 功能概述', level=1)
    doc.add_paragraph('本模块负责处理用户在电商平台选购商品、管理购物车以及结算前的准备工作。')

    doc.add_heading('2. 核心功能需求', level=1)

    doc.add_heading('F-01：添加商品到购物车', level=2)
    doc.add_paragraph('描述：用户在商品详情页点击“加入购物车”按钮。', style='List Bullet')
    doc.add_paragraph('业务规则：', style='List Bullet')
    rules_f01 = [
        '未登录用户点击时，系统应提示跳转至登录页。',
        '已登录用户添加时，若商品已在购物车中，则数量加1。',
        '若商品库存不足（库存 < 1），“加入购物车”按钮应置灰不可点击。',
        '购物车上限为 100 种不同的商品。'
    ]
    for rule in rules_f01:
        doc.add_paragraph(rule, style='List Bullet 2')

    doc.add_heading('F-02：购物车列表管理', level=2)
    doc.add_paragraph('描述：用户进入购物车页面，查看已选商品列表。', style='List Bullet')
    doc.add_paragraph('业务规则：', style='List Bullet')
    rules_f02 = [
        '列表需展示商品图片、名称、单价、选购数量、小计金额。',
        '用户可以手动修改商品数量（最小为1，最大不能超过该商品当前库存）。',
        '用户可以勾选单个或全选商品进行结算。',
        '用户可以删除单个商品，或批量删除已选商品。'
    ]
    for rule in rules_f02:
        doc.add_paragraph(rule, style='List Bullet 2')

    doc.add_heading('F-03：优惠券与价格计算', level=2)
    doc.add_paragraph('描述：系统自动计算当前选中商品的总价。', style='List Bullet')
    doc.add_paragraph('业务规则：', style='List Bullet')
    rules_f03 = [
        '总价 = Σ(单价 * 数量)。',
        '若选中商品符合满减活动（如满200减20），系统需在总价中自动扣除优惠金额。',
        '运费规则：选中商品总额满 99 元免运费，否则加收 10 元运费。'
    ]
    for rule in rules_f03:
        doc.add_paragraph(rule, style='List Bullet 2')

    doc.add_heading('3. 非功能性需求', level=1)
    doc.add_paragraph('响应时间：添加购物车操作的后端处理时间需控制在 500ms 以内。', style='List Bullet')
    doc.add_paragraph('并发处理：系统需支持 1000 人同时执行添加购物车操作而不出现库存超卖报错。', style='List Bullet')

    file_name = '电商平台购物车系统需求文档.docx'
    doc.save(file_name)
    print(f"成功生成文件: {file_name}")

if __name__ == "__main__":
    create_sample_doc()
