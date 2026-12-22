"""Native editable draw.io helpers. All coordinates are local to the parent."""
import argparse
from pathlib import Path
from base64 import b64encode

def icon_style(role):
    icons = {'router': 'router', 'gateway': 'router', 'server': 'server',
             'console': 'console-server', 'console-server': 'console-server',
             'rack': 'server', 'rack-server': 'server', 'server-rack': 'server'}
    assets = Path(__file__).resolve().parents[1] / 'assets'
    key = role.lower().replace('_', '-').replace(' ', '-')
    aliases = {'s': 'spine', 'l': 'leaf', 'bl': 'border-leaf', 'ss': 'super-spine',
               'borderleaf': 'border-leaf', 'superspine': 'super-spine',
               'core-switch': 'core', 'access-switch': 'access',
               'switch': 'core', 'generic-switch': 'core',
               'management-switch': 'management', 'mgmt-switch': 'management',
               'mgmt': 'management'}
    key = aliases.get(key, key)
    if key in ('spine', 'leaf', 'border-leaf', 'super-spine', 'core', 'access', 'management'):
        path = assets / 'switches' / (key + '.svg')
    elif key in ('fw', 'firewall'):
        path = assets / 'firewall.svg'
    elif key == 'dwdm':
        path = assets / 'dwdm.svg'
    elif key in ('ap', 'wireless-ap', 'access-point', 'wireless-access-point'):
        path = assets / 'wireless-ap.svg'
    else:
        path = assets / (icons[key] + '.svg')
    return 'shape=image;aspect=fixed;image=data:image/svg+xml,'+b64encode(path.read_bytes()).decode()+';'

import ipaddress
import xml.etree.ElementTree as ET

INK = '#142F45'
SLATE = dict(header=INK, device='#FFFFFF', border='#A0B2C0', port='#8CA3B6',
             role='#36566F', secondary='#536878', spine='#F0F5F9', leaf='#F5F6F9',
             server='#F0F7F6', domain='#E9EEF4', domain_border='#C7D4E1',
             tube='#DFEAF3', tube_border='#6385A1', blocked='#DC2626')
SPEEDS = {
    '100M':'#94A3B8', '1G':'#64748B', '10G':'#0D9488', '25G':'#EA8C24',
    '40G':'#6366F1', '100G':'#2563EB', '200G':'#9333EA',
    '400G':'#DB2777', '800G':'#86198F',
}
UNKNOWN = '#808080'
LINES = {
    **{speed:(speed,color,'') for speed,color in SPEEDS.items()},
    'management': ('Management','#B45353',''),
    'console': ('Console','#334155',''),
    'physical': ('Unknown speed', UNKNOWN, ''),
    'session': ('Established Adjacency', '#7142A9', 'dashed=1;startArrow=block;endArrow=block;'),
    'primary': ('Primary Default Route', '#00786A', 'dashed=1;dashPattern=6 3;endArrow=block;'),
    'backup': ('Backup Default Route', '#50657B', 'dashed=1;dashPattern=2 2;endArrow=block;'),
    'specific': ('Preferred Specific Route', '#155DB2', 'dashed=1;dashPattern=6 3;endArrow=block;'),
    'control': ('HA Control (speed unknown)', UNKNOWN, ''),
    'data': ('HA Data (speed unknown)', UNKNOWN, ''),
}

class Page:
    def __init__(self, name, width=1200, height=600):
        self.width = width
        self.file = ET.Element('mxfile')
        diagram = ET.SubElement(self.file, 'diagram', name=name)
        model = ET.SubElement(diagram, 'mxGraphModel', pageWidth=str(width),
                              pageHeight=str(height), background='#FFFFFF', grid='0')
        self.root = ET.SubElement(model, 'root')
        ET.SubElement(self.root, 'mxCell', id='0')
        self.used = {}
        self.layer('Base')

    def layer(self, name, visible=True):
        self.parent = str(len(self.root))
        ET.SubElement(self.root, 'mxCell', id=self.parent, parent='0',
                      value=name, visible=str(int(visible)))
        return self.parent

    def box(self, x, y, w, h, text, fill='none', color=INK, size=17,
            parent=None, meta=None, extra=''):
        uid = str(len(self.root))
        obj = self.root
        attrs = dict(id=uid, value=text)
        if meta:
            obj = ET.SubElement(obj, 'object', id=uid, label=text, **meta)
            attrs = {}
        style = (f'rounded=1;arcSize=10;fillColor={fill};strokeColor=none;'
                 f'fontColor={color};fontSize={size};fontStyle=1;whiteSpace=wrap;')
        cell = ET.SubElement(obj, 'mxCell', parent=parent or self.parent,
                             vertex='1', style=style+extra, **attrs)
        ET.SubElement(cell, 'mxGeometry', x=str(x), y=str(y), width=str(w),
                      height=str(h), **{'as':'geometry'})
        return uid

    def tube(self, x, y, w=144, h=112, vertical=True, parent=None):
        """Place on the aggregation layer behind the member links."""
        style = 'shape=cylinder3;size=12;strokeWidth=2;strokeColor=' + SLATE['tube_border'] + ';'
        if not vertical:
            style += 'direction=south;'
        return self.box(x,y,w,h,'',SLATE['tube'],parent=parent,extra=style)

    def vxlan_tunnel(self, source, target, points=(), width=122,
                     start=(0.5, 0), end=(0.5, 1)):
        """Draw a translucent VTEP-to-VTEP band on the current overlay layer."""
        style = (f'edgeStyle=none;rounded=1;arcSize=28;jumpStyle=none;'
                 f'strokeColor=#9465D7;strokeWidth={width};opacity=21;'
                 f'dashed=0;startArrow=none;endArrow=none;'
                 f'exitX={start[0]};exitY={start[1]};exitPerimeter=0;'
                 f'entryX={end[0]};entryY={end[1]};entryPerimeter=0;')
        edge = ET.SubElement(self.root, 'mxCell', id=str(len(self.root)), edge='1',
                             parent=self.parent, source=source, target=target, style=style)
        geom = ET.SubElement(edge, 'mxGeometry', relative='1', **{'as':'geometry'})
        if points:
            bends = ET.SubElement(geom, 'Array', **{'as':'points'})
            for x, y in points:
                ET.SubElement(bends, 'mxPoint', x=str(x), y=str(y))
        self.used['vxlan', 0, 'VXLAN Tunnel'] = self.parent
        return edge

    def address(self, x, y, device, port, cidr, full=False):
        addr = ipaddress.ip_interface(cidr)
        label = str(addr)
        if addr.version == 4 and not full and not port.lower().startswith(('lo','loopback')):
            n = max(1, (39-addr.network.prefixlen)//8)
            if n < 4:
                label = '.'+'.'.join(str(addr.ip).split('.')[-n:])
        meta = dict(Device=device, Interface=port, IP=str(addr), Network=str(addr.network),
                    tooltip=f'{device}  {port}  {addr}')
        return self.box(x,y,max(50,len(label)*11+14),34,label,'#155DB2','#FFFFFF',meta=meta)

    def line(self, a, b, kind, width=3, label=None, sample=False):
        name, color, extra = LINES[kind]
        if not extra:
            width = 3
        if not sample:
            self.used[kind,width,label or name] = True
        style = (f'strokeColor={color};strokeWidth={width};jumpStyle=arc;'
                 'jumpSize=14;endArrow=none;startArrow=none;')
        for arrow in ('startArrow','endArrow'):
            if arrow in extra:
                style = style.replace(arrow+'=none;', '')
        edge = ET.SubElement(self.root,'mxCell',id=str(len(self.root)),edge='1',
                             parent=self.parent,source=a,target=b,style=style+extra)
        ET.SubElement(edge,'mxGeometry',relative='1',**{'as':'geometry'})
        return edge

    def header(self, title='', summary=''):
        """Compatibility wrapper for callers using the former title bar."""
        return self.legend()

    def legend(self):
        """Call once after drawing. Expand left margin and return its width."""
        if not self.used:
            return 0
        margin = 166
        model = self.file.find('.//mxGraphModel')
        self.width += margin
        model.set('pageWidth', str(self.width))
        model.set('pageHeight',str(max(float(model.get('pageHeight')),70+82*len(self.used))))
        layers = {c.get('id') for c in self.root if c.get('parent')=='0'}
        for obj in self.root:
            c = obj if obj.tag=='mxCell' else obj.find('mxCell')
            if c.get('parent') in layers:
                for g in c.iter():
                    if 'x' in g.attrib and g.get('relative')!='1' and g.get('as')!='offset':
                        g.set('x', str(float(g.get('x'))+margin))
        self.layer('Legend')
        self.box(12,10,150,48,'Legend','#E2EAF1',INK,19)
        for i,(kind,width,label) in enumerate(self.used):
            y = 105+82*i
            if kind == 'vxlan':
                overlay = self.used[kind,width,label]
                self.box(20,y-10,37,20,'','#DFD3F4',parent=overlay,extra='strokeColor=#B8A2DC;')
                self.box(65,y-35,96,70,label,size=14,parent=overlay,
                         extra='align=left;verticalAlign=middle;')
                continue
            self.line(self.box(20,y,1,1,''),self.box(57,y,1,1,''),kind,width,sample=True)
            self.box(65,y-35,96,70,label,size=14,extra='align=left;verticalAlign=middle;')
        return margin

    def save(self, filename):
        ET.ElementTree(self.file).write(filename,encoding='utf-8')

def check(path):
    root = ET.parse(path).getroot()
    pages = list(root.iter('mxGraphModel'))
    if not pages or (root.tag=='mxfile' and len(pages)!=len(root.findall('diagram'))):
        raise ValueError('需要未压缩的 mxGraphModel')
    for page in pages:
        cells = list(page.find('root'))
        ids = {c.get('id') for c in cells}
        if None in ids or len(ids)!=len(cells):
            raise ValueError('对象 ID 缺失或重复')
        for obj in cells:
            c = obj if obj.tag=='mxCell' else obj.find('mxCell')
            for key in ('source','target','parent'):
                if key in c.attrib and c.get(key) not in ids:
                    raise ValueError((obj.get('id'),key,c.get(key)))
            if obj.get('IP') and obj.get('Network'):
                if str(ipaddress.ip_interface(obj.get('IP')).network)!=obj.get('Network'):
                    raise ValueError(obj.attrib)
    print(path,len(pages),'pages OK')

def demo(path):
    p = Page('Layer 3 Interconnect',960,312)
    ports = []
    for i,x in enumerate((25,685)):
        dev = p.box(x,83,250,180,'','#FFFFFF',extra='strokeColor=#A0B2C0;strokeWidth=2;')
        p.box(40,16,52,52,'',parent=dev,extra=icon_style('router'))
        p.box(105,16,110,52,f'R{i+1}',color='#142F45',size=22,parent=dev)
        ports.append(p.box(10,78,230,75,'Te0/0/0       ','#FFFFFF',parent=dev,extra='strokeColor=#8CA3B6;'))
        p.address(x+174,182,f'R{i+1}','Te0/0/0',f'10.0.0.{i+1}/30')
    p.line(*ports,'10G')
    p.box(395,178,170,41,'10.0.0.0/30','#FFFFFF')
    p.layer('OSPF')
    p.box(310,96,340,54,'VRF default · OSPF · Area 0 · FULL','#E2F7F2','#00786A')
    p.legend()
    p.save(path)

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('files',nargs='+')
    parser.add_argument('--demo',action='store_true')
    args = parser.parse_args()
    for path in args.files:
        if args.demo:
            demo(path)
        check(path)
