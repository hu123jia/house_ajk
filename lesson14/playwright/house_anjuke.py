import asyncio
from lxml import etree
import pandas as pd
import re
import random
from pyecharts.charts import Page, Bar, Pie
from playwright.async_api import async_playwright
import pyecharts.options as opts

# 响应处理
async def on_response(response):
    # print(f"status-->{response.status}  url-->{response.url}")
    url = response.url

    # html = etree.HTML(response.text)
    #
    # div_list = html.xpath('//div[@class="property"]')
    #
    # data = list()

    # for div in div_list:
    #     item = dict()
    #     try:
    #         item['title'] = div.xpath('.//h3/text()')[0]
    #     except:
    #         item['title'] = '无标题信息'
    #     try:
    #         item['type'] = ''.join(
    #             div.xpath('.//p[@class="property-content-info-text property-content-info-attribute"]/span/text()'))
    #     except:
    #         item['type'] = '无户型信息'
    #     try:
    #         item['area'] = div.xpath('./a/div[2]/div[1]/section/div[1]/p[2]/text()')[0].replace('\n', '').strip(' ')
    #     except:
    #         item['area'] = '无面积信息'
    #     try:
    #         item['floor'] = div.xpath('./a/div[2]/div[1]/section/div[1]/p[4]/text()')[0].replace('\n', '').strip(' ')
    #     except:
    #         item['floor'] = '无楼层信息'
    #     try:
    #         item['build_time'] = div.xpath('./a/div[2]/div[1]/section/div[1]/p[5]/text()')[0].replace('\n', '').strip(' ')
    #     except:
    #         item['build_time'] = '无建造时间信息'
    #     try:
    #         item['location'] = ''.join(div.xpath('./a/div[2]/div[1]/section/div[2]/p[2]//span/text()')).replace('\n', '').strip(' ')
    #     except:
    #         item['location'] = '无位置信息'
    #     try:
    #         item['total_price'] = ''.join(div.xpath('./a/div[2]/div[2]/p[1]//span/text()')).replace('\n', '').strip(' ')
    #     except:
    #         item['total_price'] = '无总价信息'
    #     try:
    #         item['unit_price'] = div.xpath("./a/div[2]/div[2]/p[2]/text()")[0].replace('\n', '').strip(' ')
    #     except:
    #         item['unit_price'] = '无单价信息'
    #     try:
    #         item["imgs_url"] = list()
    #     except:
    #         item["imgs_url"] = "null"
    #     print(item)
    #
    #     # 存入mysql(逐条)
    #     # self.save_mysql(item)
    #
    #     # 存入json表单(逐条)
    #     # self.save_json(item)
    #
    #     # 存入mysql(逐条)
    #     # self.save_mongoDB(item)
    #
    #     data.append(item)
    #
    # # 存入excel(全部)
    # df = save_excel(data)

    if "aweme/v1/web/general/search/single/" in url:
        try:
            json_data = await response.json()
            print(f"捕获接口: {url}")
            print(json_data)
        except Exception as e:
            print(f"[解析失败] {url} -> {e}")


async def auto_scroll(page, scroll_count=10):
    """

    模拟自然滚动行为
    :param page: Playwright 页面对象
    :param scroll_count: 总滚动次数
    :param total_duration: 滚动总时长（秒）
    """
    for i in range(scroll_count):
        print(f"滚动次数: {i + 1}")

        # 随机生成每次滚动的总长度
        scroll_amount = random.randint(500, 1000)

        # 随机生成间隔次数
        # interval_count = random.randint(3, 6)  # 每次滚动分成3到6次小滚动

        # 每次小滚动的总长度需要达到或超过 scroll_amount
        current_scroll = 0
        while current_scroll < scroll_amount:
            # 随机生成每次小滚动的长度
            small_scroll = random.randint(50, 200)  # 每次小滚动的长度在50到200像素之间
            current_scroll += small_scroll

            # 模拟小滚动操作
            await page.mouse.wheel(0, small_scroll)
            await asyncio.sleep(random.uniform(0.1, 0.3))  # 每次小滚动的间隔时间

        # 每次大滚动完成后休息1-3秒
        await asyncio.sleep(random.uniform(1, 3))

def save_excel(self,data):
    df = pd.DataFrame(data)

    # 检查是否存在 Excel 文件,如果不存在则创建一个新的
    try:
        existing_df = pd.read_excel('data.xlsx')
        # 将新数据追加到现有 Excel 文件中
        df = pd.concat([existing_df, df], ignore_index=True)
    except FileNotFoundError:
        # 创建一个新的 Excel 文件
        pass

    df.to_excel('data.xlsx', index=False)
    print("保存数据至excel成功......")

    return df

def drawing(self,df):
    # 创建Page对象
    page = Page(layout=Page.DraggablePageLayout)

    # 第一页:房源类型分布
    house_type_dist = (
        Pie()
        .add("", list(zip(df['type'].unique(), df['type'].value_counts().tolist())), radius=["40%", "70%"])
        .set_global_opts(
            title_opts=opts.TitleOpts(title="房源类型分布"),
            legend_opts=opts.LegendOpts(type_="scroll", pos_left="20%", pos_right="20%"),
        )
        .set_series_opts(
            label_opts=opts.LabelOpts(
                formatter="{b}: {d}%"
            )
        )
    )
    page.add(house_type_dist)

    # 第二页:总价和单价分布
    total_price_dist = (
        Bar()
        .add_xaxis(list(df['total_price'].unique()))
        .add_yaxis("", df['total_price'].value_counts().tolist())
        .set_global_opts(title_opts=opts.TitleOpts(title="总价分布"))
    )
    unit_price_dist = (
        Bar()
        .add_xaxis(list(df['unit_price'].unique()))
        .add_yaxis("", df['unit_price'].value_counts().tolist())
        .set_global_opts(title_opts=opts.TitleOpts(title="单价分布"))
    )
    page.add(total_price_dist, unit_price_dist)

    # 第三页:面积和楼层分布
    area_dist = (
        Bar()
        .add_xaxis(list(df['area'].unique()))
        .add_yaxis("", df['area'].value_counts().tolist())
        .set_global_opts(title_opts=opts.TitleOpts(title="面积分布"))
    )
    floor_dist = (
        Pie()
        .add("", list(zip(df['floor'].unique(), df['floor'].value_counts().tolist())), radius=["40%", "70%"])
        .set_global_opts(
            title_opts=opts.TitleOpts(title="楼层分布"),
            legend_opts=opts.LegendOpts(type_="scroll", pos_left="20%", pos_right="20%"),
        )
        .set_series_opts(
            label_opts=opts.LabelOpts(
                formatter="{b}: {d}%"
            )
        )
    )
    page.add(area_dist, floor_dist)

    # 渲染多页面图表
    page.render("house_data_visualization.html")
    print("图像绘制成功......")

# 主函数
async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=50)
        context = await browser.new_context()

        # JS 注入（比如防检测）
        await context.add_init_script(path="anjuke_stealth.min.js")

        page = await context.new_page()
        page.on("response", on_response)

        await page.goto("https://cs.anjuke.com/community/yuelu/", timeout=60000)
        # await page.wait_for_load_state('load')
        await page.wait_for_load_state('networkidle')
        # goods_list = page.eval_on_selector_all(
        #     ".categories",
        #     """elements => {
        #         return elements.map(el => ({
        #             id: el.getAttribute('data-id'),  // 获取自定义属性data-id
        #             name: el.querySelector('.name').textContent,  // 获取子元素名称文本
        #             price: el.querySelector('.price').textContent  // 获取子元素价格文本
        #         }));
        #     }"""
        # )
        iterator = await page.locator('.li-info').all()
        # element = await page.eval_on_selector_all('',)
        for el in iterator:
            title = await el.locator('div.nowrap-min.li-community-title').text_content()
            tags = await el.locator('div.prop-tags > span').all_text_contents()
            tag = [text.strip(' ').replace('\n', '') for text in tags]
            details = await el.locator('div.detail.nowrap-max > span').all_text_contents()
            detail = [text.strip(' ').replace('\n', '') for text in details]
            print(tag,title,*detail,sep='')
        input("请登录")
        print("开始自动滚动页面")
        await auto_scroll(page,scroll_count=10)
        print("滚动结束")
        await asyncio.sleep(200)
        await browser.close()


# 启动程序
asyncio.run(main())
