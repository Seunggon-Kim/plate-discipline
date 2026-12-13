# -*- coding: utf-8 -*-
"""화면 모양만 다루는 파일. 유사도 계산은 app.py에 있다."""
import re
from dash import dcc, html

INK, SUB, LINE = '#16223a', '#5b667a', '#e3e7ee'
BLUE, ORANGE = '#1f6fd1', '#e8590c'
FONT = 'Pretendard, "Malgun Gothic", sans-serif'
DIVERGING = [[0, '#2166ac'], [0.5, '#dfe3e9'], [1, '#c8373a']]
YEARS = ['#a9c6ea', '#93b6e3', '#7da6dc', '#6796d4', '#5186cb', '#3c76c0', '#2a66b1', '#1c569e', '#114688', '#083570']

# 긴 이름이 먼저 와야 짧은 이름으로 잘못 바뀌지 않는다
NAMES = [('Out Zone Swing%', 'O-Swing%'), ('Out Zone Contact%', 'O-Contact%'), ('Zone Swing%', 'Z-Swing%'),
         ('Zone Contact%', 'Z-Contact%'), ('First Pitch Swing%', '초구 스윙%'), ('First Pitch Strike%', '초구 스트라이크%'),
         ('Swstr%', 'SwStr%'), ('Cstr%', 'CStr%'), ('Csw%', 'CSW%'), ('Exitspeed Avg', '평균 타구 속도'),
         ('Exitspeed Max', '최고 타구 속도'), ('Angle Avg', '평균 발사각'), ('Gb%', 'GB%'), ('Fb%', 'FB%'), ('Ld%', 'LD%'),
         ('Pu%', 'PU%'), ('유클리디안', '유클리드'), ('유클리드 거리', '거리')]


def rename(text):
    for a, b in NAMES:
        text = text.replace(a, b)
    return text


def rename_all(values):
    return None if values is None else [rename(str(v)) for v in values]


def table(fig):
    """plotly 표를 글자가 잘리지 않는 HTML 표로 바꾼다."""
    t = fig.data[0]
    heads = [rename(h) for h in t.header.values]
    rows = list(zip(*[list(c) for c in t.cells.values]))

    def cell(head, v):
        if head == '연도':
            return str(int(float(v)))
        if head == '거리':
            return v if isinstance(v, str) else f'{float(v):.2f}'
        return v if isinstance(v, str) else f'{float(v):.1f}'

    body = []
    for i, r in enumerate(rows):
        cls = 'me' if i == 0 else 'avg' if i == len(rows) - 1 else ''
        body.append(html.Tr([html.Td(cell(h, v), className='name' if h in ('타자', '투수') else '') for h, v in zip(heads, r)], className=cls))
    return html.Div(html.Table([
        html.Thead(html.Tr([html.Th(h, className='name' if h in ('타자', '투수') else '') for h in heads])),
        html.Tbody(body)]), className='table-wrap')


def base(fig, height, **margin):
    m = dict(l=8, r=16, t=8, b=40)
    m.update(margin)
    fig.update_layout(title=None, height=height, margin=m, template='plotly_white', font=dict(family=FONT, size=13, color=INK),
                      paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                      hoverlabel=dict(bgcolor='white', bordercolor=LINE, font=dict(family=FONT, size=13, color=INK)))
    fig.update_xaxes(gridcolor=LINE, zerolinecolor='#aab3c2', tickfont=dict(color=SUB, size=12), title_font=dict(color=SUB, size=12))
    fig.update_yaxes(gridcolor=LINE, zeroline=False, tickfont=dict(size=13))


def strip(fig):
    base(fig, 190)
    d = fig.data[0]
    x = [float(v) for v in d.x]
    top = sorted(range(len(x)), key=lambda i: x[i])[:5]
    fig.update_traces(hovertext=rename_all(d.hovertext), marker=dict(color=BLUE), jitter=1, width=0.9, selectedpoints=top,
                      selected=dict(marker=dict(color=ORANGE, opacity=1, size=11)), unselected=dict(marker=dict(color=BLUE, opacity=0.35)))
    fig.update_xaxes(title='거리', fixedrange=True, rangemode='tozero')
    fig.update_yaxes(title=None, fixedrange=True, showticklabels=False)


def percentile(fig):
    d = fig.data[0]
    few = len(d.y) < 4
    base(fig, 230 if few else 380, b=32)
    fig.update_traces(y=rename_all(d.y), width=0.36 if few else 0.56, marker=dict(colorscale=DIVERGING, line=dict(width=0)), cliponaxis=False)
    fig.update_shapes(line=dict(color='#c3cad6', width=1, dash='dot'), layer='below')
    fig.update_xaxes(range=[0, 106], tickvals=[5, 50, 95], showgrid=False, fixedrange=True)
    fig.update_yaxes(ticksuffix='  ', automargin=True, fixedrange=True)


def difference(fig):
    n = len(fig.data[0].y)
    base(fig, 230 if n < 9 else 400, b=32)
    d = fig.data[0]
    fig.update_traces(y=rename_all(d.y), hovertext=rename_all(d.hovertext), width=0.5 if n < 9 else 0.6, cliponaxis=False,
                      text=[f'{float(v):+.1f}' for v in d.x], marker=dict(colorscale=DIVERGING, line=dict(width=0), showscale=False, cmin=-12, cmax=12))
    fig.update_xaxes(zeroline=True, fixedrange=True)
    fig.update_yaxes(ticksuffix='  ', automargin=True, fixedrange=True)


def scatter(fig):
    base(fig, 520, l=8, b=48)
    for t in fig.data:
        t.marker.color = YEARS[min(max(int(t.name) - 2015, 0), 9)]
        t.marker.size = 9
        t.marker.opacity = 0.9
        t.marker.line = dict(color='white', width=1)
        t.hovertext = rename_all(t.hovertext)
    ax = dict(linecolor='#aab3c2', linewidth=1, mirror=False)
    fig.update_xaxes(title='Plate Discipline 거리', **ax)
    fig.update_yaxes(title='타구 지표 거리', **ax)
    fig.update_layout(legend=dict(title=None, orientation='h', x=0, y=1.02, xanchor='left', yanchor='bottom', bgcolor='rgba(0,0,0,0)',
                                  borderwidth=0, font=dict(size=12, color=SUB)), margin=dict(t=44))


TEXT = {
    'table': ('가장 비슷한 다섯 시즌', '거리가 0에 가까울수록 비슷합니다. 맨 위가 선택한 선수, 맨 아래가 그 시즌 리그 평균입니다.{extra}'),
    'strip': ('전체 비교 대상의 거리', '점 하나가 한 선수의 한 시즌입니다. 주황색이 위 표의 다섯 시즌입니다.'),
    'percentile': ('백분위', '100에 가까울수록 그 시즌 상위권입니다. {pa} 흐리게 표시합니다.'),
    'difference': ('리그 평균과의 차이', '선택한 시즌의 리그 평균을 0으로 놓고 비교합니다.'),
    'scatter': ('두 거리를 함께 보기', '왼쪽 아래에 있을수록 공을 고르는 성향과 타구가 모두 비슷합니다. 점 색은 시즌입니다.'),
}
PA = {'타자': '타석이 340(2020년은 126)보다 적으면', '투수': '상대 타석이 202(2020년은 75)보다 적으면'}


def card(kind, fig, who):
    title, desc = TEXT[kind]
    extra = ''
    if kind == 'table':
        # 리그 평균 행의 최고 타구 속도는 원본 데이터가 평균이 아니라 리그 최고값이다
        if 'Exitspeed Max' in fig.data[0].header.values:
            extra = ' 단, 최고 타구 속도는 리그 최고 기록입니다.'
        content = table(fig)
    else:
        {'strip': strip, 'percentile': percentile, 'difference': difference, 'scatter': scatter}[kind](fig)
        content = dcc.Graph(figure=fig, config={'displayModeBar': False, 'responsive': True})
    return [html.H3(title), html.P(desc.format(pa=PA[who], extra=extra)), content]


def player(name, year, pa, who):
    return [html.Strong(name), html.Span(f'{year} 시즌'), html.Span(f"{'상대 타석' if who == '투수' else '타석'} {int(pa)}")]


def options(df, id_col, name_col):
    """화면에는 이름과 시즌만 보이고, MLB ID로도 검색된다."""
    names = list(zip(df[id_col], df[name_col], df['game_year']))
    seen = {}
    for _, n, y in names:
        seen[(n, y)] = seen.get((n, y), 0) + 1
    out = []
    for v, n, y in names:
        mlb = re.search(r'_(\d+)_\d{4}$', v)
        mlb = mlb.group(1) if mlb else ''
        out.append({'label': f'{n} ({y})' + (f' · {mlb}' if seen[(n, y)] > 1 else ''), 'value': v, 'search': f'{n} {y} {mlb}'})
    return out


def analysis(p, who, opts, default):
    """p: 'batter' 또는 'pitcher'. 상자 순서는 콜백이 돌려주는 순서와 같다."""
    box = lambda s, c='': html.Div(id=f'{p}-{s}-container', className=f'card {c}')
    return html.Div([
        html.Div([
            html.Label(f'{who} 선택', htmlFor=f'{p}-dropdown'),
            dcc.Dropdown(id=f'{p}-dropdown', options=opts, value=default, clearable=False, placeholder='이름, 시즌 또는 MLB ID로 찾기', optionHeight=38),
            html.Div(id=f'{p}-output-container', className='player'),
        ], className='picker'),
        dcc.Loading(html.Div([
            html.H2('Plate Discipline 지표'),
            html.Div([box('similarity-graph', 'wide'), box('similarity-strip', ''), box('similarity-strip-batted-ball', ''),
                      box('similarity-graph-batted-ball', 'wide')], className='grid'),
            html.H2('타구 지표 (Batted Ball)'),
            html.Div([box('percentile-bar-chart', 'wide'), box('difference-from-avg-chart', ''), box('difference-from-avg-chart-batted-ball', ''),
                      box('percentile-bar-chart-batted-ball', 'wide')], className='grid'),
            html.H2('종합 비교'),
            html.Div([box('euclidean-distance-scatter', 'wide')], className='grid'),
        ]), color=BLUE, delay_show=250, overlay_style={'visibility': 'visible', 'opacity': .45}),
    ])
