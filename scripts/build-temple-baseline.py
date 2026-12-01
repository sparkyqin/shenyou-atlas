"""Build a bounded historical checklist, without treating area guides as individual temples."""
from pathlib import Path
import json

BUD = {
'北京':'广济寺,法源寺,佛牙舍利塔,广化寺,通教寺,雍和宫,西黄寺',
'天津':'大悲院','河北':'正定临济塔院,承德普宁寺',
'山西':'太原崇善寺,大同上华严寺,交城玄中寺,五台山显通寺,五台山塔院寺,五台山菩萨顶,五台山殊像寺,五台山罗睺寺,五台山金阁寺,五台山广宗寺,五台山碧山寺,五台山十方堂,五台山黛螺顶,五台山观音洞',
'辽宁':'沈阳般若寺,沈阳慈恩寺','吉林':'长春般若寺,长春地藏寺,吉林观音古刹','黑龙江':'哈尔滨极乐寺',
'上海':'玉佛寺,静安寺,龙华寺,沉香阁,圆明讲堂',
'江苏':'南京灵谷寺,南京栖霞寺,苏州寒山寺,苏州西园戒幢寺,苏州灵岩山寺,镇江金山江天寺,镇江焦山定慧寺,常州天宁寺,常熟虞山兴福寺,南通广教寺,扬州大明寺,邗江高旻寺,句容隆昌寺',
'浙江':'杭州灵隐寺,杭州净慈寺,宁波七塔寺,天童寺,阿育王寺,新昌大佛寺,普陀山普济寺,普陀山法雨寺,普陀山慧济寺,天台国清寺（包括智者塔院）,天台高明寺,天台方广寺,温州江心寺',
'安徽':'合肥明教寺,安庆迎江寺,潜山乾元禅寺,琅琊寺,芜湖广济寺,九华山化城寺,九华山肉身殿,九华山百岁宫,九华山甘露寺,九华山祗园寺,九华山天台寺,九华山旃檀林,九华山慧居寺,九华山上禅堂',
'福建':'福州涌泉寺,福州西禅寺,福州林阳寺,福州地藏寺,雪峰崇圣寺,厦门南普陀寺,莆田广化寺,莆田囊山慈寿寺,莆田光孝寺,福清万福寺,泉州开元寺,晋江龙山寺,漳州南山寺,宁德支提华严寺',
'江西':'九江能仁寺,九江东林寺,永修真如寺,吉安青原山净居寺','山东':'济南千佛山兴国禅寺,青岛湛山寺','河南':'洛阳白马寺,少林寺',
'湖北':'武汉归元寺,武汉宝通寺,黄梅五祖寺,当阳玉泉寺','湖南':'长沙岳麓山寺,长沙开福寺,南岳祝圣寺,南岳福严寺,南岳南台寺,南岳上封寺',
'广东':'广州六榕寺,曲江南华寺,乳源云门寺,肇庆庆云寺,潮阳灵山寺,潮州开元寺','广西':'桂平洗石庵',
'四川':'成都昭觉寺,成都文殊院,新都宝光寺,乐山乌尤寺,重庆罗汉寺,重庆慈云寺,梁平双桂堂,峨眉山报国寺,峨眉山万年寺,峨眉山洪椿坪,峨眉山洗象池,峨眉山金顶',
'贵州':'贵阳宏福寺,贵阳黔明寺','云南':'昆明圆通寺,昆明筇竹寺,昆明华亭寺,鸡足山祝圣寺,鸡足山铜瓦殿',
'陕西':'西安大慈恩寺,西安大兴善寺,西安卧龙寺,西安广仁寺,长安兴教寺,长安香积寺,长安净业寺,户县草堂寺','宁夏':'银川海宝塔寺'}
TAO={'北京':'白云观','辽宁':'沈阳太清宫,千山无量观','江苏':'茅山道院','浙江':'杭州抱朴道院','江西':'龙虎山天师府','山东':'崂山太清宫,泰山碧霞祠','河南':'嵩山中岳庙','湖北':'武汉长春观,武当山紫霄宫,武当山太和宫（包括金顶）','广东':'罗浮山冲虚古观','四川':'成都青羊宫,青城山常道观（包括天师洞）,青城山祖师殿','陕西':'西安八仙宫,楼观台,华山玉泉院,华山镇岳宫,华山东道院'}
SOURCE='https://zh.wikisource.org/zh-hans/国务院批转国务院宗教事务局《关于确定汉族地区佛道教全国重点寺观的报告》的通知'

def build(data):
    aliases = {
      '北京雍和宫':['雍和宫'], '北京白云观':['白云观'], '上海玉佛禅寺':['玉佛寺'],
      '天津大悲禅院':['大悲院'], '终南山楼观台':['楼观台'],
      '青城山天师洞':['青城山常道观（包括天师洞）'],
      '青城山天师洞（常道观）':['青城山常道观（包括天师洞）'],
      '天台国清寺':['天台国清寺（包括智者塔院）'],
      '镇江金山寺':['镇江金山江天寺']
    }
    records=[]
    for tradition,groups in [('佛寺',BUD),('道观',TAO)]:
      for region,names in groups.items():
        for name in names.split(','):
          row={'id':'historical-1983-'+str(len(records)+1),'name':name,'region':region,'type':tradition,'status':'pending'}
          if name.startswith(('重庆','梁平')):row['region']='重庆';row['historicalRegion']=region
          for t in data['temples']:
            candidates=[t['name']]+t.get('aliases',[])+aliases.get(t['name'],[])
            if row['region']!=t['region']:continue
            if name in candidates:
              row.update(status='guide',templeId=t['id']);break
            # Match explicit place-prefixed names to a named individual temple, never a temple group.
            if t['name'] in name and len(t['name'])>=3 and not any(s in t['name'] for s in ['宫观群','寺院群']):
              row.update(status='guide',templeId=t['id']);break
          if row['status']=='pending':
            for prefix,tid in [('五台山','wutai'),('普陀山','putuo'),('九华山','jiuhua'),('峨眉山','emei'),('武当山','wudang')]:
              if name.startswith(prefix):row.update(status='area',templeId=tid);break
          records.append(row)
    assert len(records)==163
    assert sum(x['type']=='佛寺' for x in records)==142
    assert sum(x['type']=='道观' for x in records)==21
    data['templeBaseline']={
      'title':'1983年重点寺观历史名录对照','source':SOURCE,'year':1983,'updatedAt':'2026-12-01',
      'note':'参照国发〔1983〕60号附件的维基文库录本，部分地名作阅读性简化。此为历史、特定范围的163项对照，不是现行全国寺观全集；未纳入这份历史名单的法门寺、藏传佛教寺院、港澳台及民间信仰庙宇另行研究。名录对照不代表已完成逐殿供奉核验。',
      'records':records}
    return records

if __name__=='__main__':
    p=Path(__file__).resolve().parents[1]/'dist/data.js'
    data=json.loads(p.read_text().removeprefix('window.ATLAS_DATA = ').strip().removesuffix(';'))
    records=build(data)
    p.write_text('window.ATLAS_DATA = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n')
    print({status:sum(x['status']==status for x in records) for status in ['guide','area','pending']})
