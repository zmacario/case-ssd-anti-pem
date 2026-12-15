# Gera o case anti-PEM no Fusion a partir dos parametros de usuario.
# Rodar em um design que ja tenha os userParameters (ssd_*, pcb_*, usbc_*, etc.).
# Unidades internas do Fusion: cm. Os parametros sao lidos e convertidos.
import adsk.core, adsk.fusion

def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    up = design.userParameters
    # v2 reduzido (2026-12-13): grip_h 0.8, bumper_e 2.0, tpu_e 1.0, folga 0.2, relevo_h 0.5, parede 2.2, pe_h 1.0,
    # cabeca_p 4.4, junta_int 3.9, aba_cobre_l 2.0, parede_lat 11.3, paraf_borda 7.5, parede_fundo 5.0,
    # parede_usb_extra 3.25, tampa_folga 0.3, tampa_flange 1.2 (v1 em gerar_case_v1_completo.py)
    # v2b (paredes >= 1,2 mm): junta_int 3.4, paraf_borda 7.7, parede_lat 11.9; v2c: nervuras poste-parede com largura = poste_d (6 mm)
    # v3f (2026-12-15): cascas = v3b impressas; bumper 3 mm com abertura p/ cabo 12x7 na altura original, sem calco
    # v3g (2026-12-15): ancora do tampao em cauda de andorinha 45 graus (imprime sem suporte de slicer)
    # v3h (2026-12-15): flange do tampao com a mesma altura do bumper (bz0..bz1), antes subia 1,6 mm acima
    # v3d (2026-12-15): bumper_e 2 -> 3 mm (so bumper e tampao mudam; cascas identicas)
    # v3 (2026-12-14): PETG, nervuras de PETG trocadas por sulcos entre elas (face +relevo_h, altura igual)
    # (2026-12-12) parede_lat 11.8, paraf_borda 8.0, junta_int 4.4, cabeca_p 5.6, cabeca_d 6.0 (M3x10 ISO 7380 abaulada; pino do pe 3,3 mm)
    def P(n):  # valor em mm
        return up.itemByName(n).value * 10.0
    VI = adsk.core.ValueInput
    root = design.rootComponent

    # apaga componentes gerados anteriormente
    for nm in ['Placa_TM310', 'Case']:
        for i in range(root.occurrences.count - 1, -1, -1):
            o = root.occurrences.item(i)
            if o.component.name == nm:
                o.deleteMe()

    # ---------- geometria derivada (mm) ----------
    ssd_c, ssd_l, ssd_e = P('ssd_c'), P('ssd_l'), P('ssd_e')
    pcb_a, pcb_w, pcb_e = P('pcb_c'), P('pcb_l'), P('pcb_e')
    gap = P('sata_gap'); pcb_z = P('pcb_z')
    comp_h = P('comp_h')            # altura max componentes incl. PCB
    usb_w, usb_h_tot, usb_len, usb_proj = P('usbc_w'), P('usbc_htot'), P('usbc_len'), P('usbc_proj')
    furo_d, furo_borda = P('furo_d'), P('furo_borda')
    folga, al, tpu, parede, parede_lat = P('folga'), P('blind_e'), P('tpu_e'), P('parede'), P('parede_lat')
    end_extra, bump = P('parede_usb_extra'), P('bumper_e')
    r_ext = P('raio_ext')

    s = tpu + folga + al                      # pilha interna ate a face interna da PETG
    px0 = ssd_c + gap; px1 = px0 + pcb_a      # PCB em X
    py0 = (ssd_l - pcb_w) / 2.0; py1 = py0 + pcb_w
    usb_y = ssd_l / 2.0
    usb_z0 = pcb_z + pcb_e; usb_z1 = pcb_z + usb_h_tot
    usb_zc = (usb_z0 + usb_z1) / 2.0; usb_h = usb_z1 - usb_z0
    usb_tip = px1 + usb_proj
    ymin_in = min(0.0, py0); ymax_in = max(ssd_l, py1)
    zmin_in = min(0.0, pcb_z, -P('sata_baixo')); zmax_in = max(ssd_e, pcb_z + comp_h)

    cav = [-s, ymin_in - s, zmin_in - s, px1 + 0.2 + al, ymax_in + s, zmax_in + s]
    outer_x1 = usb_tip + 0.3 + end_extra + P('rebaixo')     # face externa da parede do USB
    out = [cav[0] - P('parede_fundo') - P('rebaixo'), cav[1] - parede_lat, cav[2] - parede, outer_x1, cav[4] + parede_lat, cav[5] + parede]
    split_z = ssd_e / 2.0

    def cm(v): return v / 10.0

    def new_comp(name):
        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ.component.name = name
        return occ.component

    def box(comp, b, op, targets=None, name=None):
        x0, y0, z0, x1, y1, z1 = b
        sk = comp.sketches.add(comp.xYConstructionPlane)
        sk.isComputeDeferred = True
        sk.sketchCurves.sketchLines.addTwoPointRectangle(adsk.core.Point3D.create(cm(x0), cm(y0), 0), adsk.core.Point3D.create(cm(x1), cm(y1), 0))
        sk.isComputeDeferred = False
        ext = comp.features.extrudeFeatures
        inp = ext.createInput(sk.profiles.item(0), op)
        inp.startExtent = adsk.fusion.OffsetStartDefinition.create(VI.createByReal(cm(z0)))
        inp.setDistanceExtent(False, VI.createByReal(cm(z1 - z0)))
        if targets: inp.participantBodies = targets
        f = ext.add(inp)
        sk.isVisible = False
        if name and f.bodies.count: f.bodies.item(0).name = name
        return f

    def cyl(comp, cx, cy, r, z0, z1, op, targets=None):
        sk = comp.sketches.add(comp.xYConstructionPlane)
        sk.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(cm(cx), cm(cy), 0), cm(r))
        ext = comp.features.extrudeFeatures
        inp = ext.createInput(sk.profiles.item(0), op)
        inp.startExtent = adsk.fusion.OffsetStartDefinition.create(VI.createByReal(cm(z0)))
        inp.setDistanceExtent(False, VI.createByReal(cm(z1 - z0)))
        if targets: inp.participantBodies = targets
        f = ext.add(inp)
        sk.isVisible = False
        return f

    def vert_edges(body, pred):
        col = adsk.core.ObjectCollection.create()
        for e in body.edges:
            a, b = e.startVertex.geometry, e.endVertex.geometry
            if abs(a.x - b.x) < 1e-6 and abs(a.y - b.y) < 1e-6 and pred(a.x * 10, a.y * 10):
                col.add(e)
        return col

    def fillet(comp, edges, r):
        if edges.count == 0: return
        fi = comp.features.filletFeatures.createInput()
        fi.addConstantRadiusEdgeSet(edges, VI.createByReal(cm(r)), True)
        comp.features.filletFeatures.add(fi)

    NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    CUT = adsk.fusion.FeatureOperations.CutFeatureOperation
    JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation

    # ---------- Placa TM310-9201R (referencia) ----------
    pc = new_comp('Placa_TM310')
    pcb = box(pc, [px0, py0, pcb_z, px1, py1, pcb_z + pcb_e], NEW, name='PCB').bodies.item(0)
    for fy in [py0 + furo_borda + furo_d / 2, py1 - furo_borda - furo_d / 2]:
        cyl(pc, px0 + pcb_a / 2, fy, furo_d / 2, pcb_z - 1, pcb_z + pcb_e + 1, CUT, [pcb])
    box(pc, [usb_tip - usb_len, usb_y - usb_w / 2, usb_z0, usb_tip, usb_y + usb_w / 2, usb_z1], NEW, name='USB-C')

    # ---------- Case ----------
    cc = new_comp('Case')
    E = box(cc, out, NEW, name='Casca').bodies.item(0)
    fillet(cc, vert_edges(E, lambda x, y: True), r_ext)

    # bumper TPU continuo: anel em volta do case, alojado num rebaixo da casca
    # e preso entre as abas (topo e base) das duas metades -> so sai abrindo o case
    reb, aba = P('rebaixo'), P('aba')
    bz0, bz1 = out[2] + aba, out[5] - aba
    Bo = box(cc, [out[0] - bump, out[1] - bump, bz0, out[3] + bump, out[4] + bump, bz1], NEW, name='Bumper_TPU').bodies.item(0)
    fillet(cc, vert_edges(Bo, lambda x, y: True), r_ext + bump)
    Ri = box(cc, [out[0] + reb, out[1] + reb, bz0 - 1, out[3] - reb, out[4] - reb, bz1 + 1], NEW, name='tmp').bodies.item(0)
    fillet(cc, vert_edges(Ri, lambda x, y: True), r_ext - reb)
    t = adsk.core.ObjectCollection.create(); t.add(Ri)
    ci = cc.features.combineFeatures.createInput(Bo, t); ci.operation = CUT; ci.isKeepToolBodies = False
    cc.features.combineFeatures.add(ci)
    t = adsk.core.ObjectCollection.create(); t.add(Bo)
    ci = cc.features.combineFeatures.createInput(E, t); ci.operation = CUT; ci.isKeepToolBodies = True
    cc.features.combineFeatures.add(ci)

    # cavidade, abertura USB e bolso para o plug
    box(cc, cav, CUT, [E])
    cl = P('usb_folga')
    box(cc, [px1 - 0.5, usb_y - usb_w / 2 - cl, usb_zc - usb_h / 2 - cl, out[3] + 1, usb_y + usb_w / 2 + cl, usb_zc + usb_h / 2 + cl], CUT, [E])
    if end_extra > 0:
        box(cc, [usb_tip + 0.3, usb_y - P('plug_w') / 2, usb_zc - P('plug_h') / 2, out[3] + bump + 1, usb_y + P('plug_w') / 2, usb_zc + P('plug_h') / 2], CUT, [E, Bo])

    # postes de fixacao da placa
    fx = px0 + pcb_a / 2
    for fy in [py0 + furo_borda + furo_d / 2, py1 - furo_borda - furo_d / 2]:
        cyl(cc, fx, fy, P('poste_d') / 2, cav[2] - 0.5, pcb_z, JOIN, [E])
        cyl(cc, fx, fy, P('piloto_d') / 2, cav[2] - 1.0, pcb_z + 0.1, CUT, [E])
    # nervuras ligando os postes da placa a parede lateral mais proxima (pedido do usuario)
    if not up.itemByName('nervura_poste_l'): up.add('nervura_poste_l', VI.createByString('poste_d'), 'mm', 'largura da nervura poste-parede')
    wn = P('nervura_poste_l')
    nerv = []
    for fy in [py0 + furo_borda + furo_d / 2, py1 - furo_borda - furo_d / 2]:
        yw = cav[1] if fy < usb_y else cav[4]
        y0n, y1n = (yw - 0.5, fy) if yw < fy else (fy, yw + 0.5)
        box(cc, [fx - wn / 2, y0n, cav[2] - 0.5, fx + wn / 2, y1n, pcb_z], JOIN, [E])
        cyl(cc, fx, fy, P('piloto_d') / 2, cav[2] - 1.0, pcb_z + 0.1, CUT, [E])
        nerv.append((fy, yw))

    # parafusos que unem as metades (M3 + inserto), cabecas na face de baixo
    sy = [out[1] + P('paraf_borda'), out[4] - P('paraf_borda')]
    for x in [P('paraf_x1'), P('paraf_x2')]:
        for y in sy:
            # cabecas por baixo (metade inferior), insertos na metade superior
            cyl(cc, x, y, P('passagem_d') / 2, out[2] - 1, split_z, CUT, [E])
            cyl(cc, x, y, P('cabeca_d') / 2, out[2] - 1, out[2] + P('cabeca_p'), CUT, [E])
            cyl(cc, x, y, P('inserto_d') / 2, split_z, split_z + P('inserto_p'), CUT, [E])

    # divide a casca em inferior/superior
    pin = cc.constructionPlanes.createInput()
    pin.setByOffset(cc.xYConstructionPlane, VI.createByReal(cm(split_z)))
    pl = cc.constructionPlanes.add(pin); pl.isLightBulbOn = False
    si = cc.features.splitBodyFeatures.createInput(E, pl, True)
    sf = cc.features.splitBodyFeatures.add(si)
    for b in sf.bodies:
        b.name = 'Casca_PETG_Superior' if b.boundingBox.maxPoint.z * 10 > split_z + 1 else 'Casca_PETG_Inferior'

    # rebaixo nas faces de encaixe para as abas de cobre (2 camadas) nao abrirem a junta
    ar, ad = P('aba_cobre_l'), P('aba_cobre_p')
    box(cc, [cav[0] - ar, cav[1] - ar, split_z - ad, cav[3] + ar, cav[4] + ar, split_z + ad], CUT, list(sf.bodies))
    # o rebaixo do cobre contorna os parafusos: anel de PETG de 1,2 mm em volta do inserto/passagem
    # (a fita de cobre e recortada em volta dos parafusos na montagem)
    rc = P('inserto_d') / 2 + 1.2
    Ti0 = cc.bRepBodies.itemByName('Casca_PETG_Inferior'); Ts0 = cc.bRepBodies.itemByName('Casca_PETG_Superior')
    for x in [P('paraf_x1'), P('paraf_x2')]:
        for y in sy:
            cyl(cc, x, y, rc, split_z - ad - 0.01, split_z, JOIN, [Ti0])
            cyl(cc, x, y, rc, split_z, split_z + ad + 0.01, JOIN, [Ts0])
            cyl(cc, x, y, P('passagem_d') / 2, split_z - ad - 0.5, split_z + 0.01, CUT, [Ti0])
            cyl(cc, x, y, P('inserto_d') / 2, split_z - 0.01, split_z + ad + 0.5, CUT, [Ts0])

    # blindagem: fita de cobre (adesivo condutivo) + Kapton por dentro, colada na casca
    # vedacao: aba plana de TPU na BASE do bumper (bumper + junta = peca unica, imprime deitada).
    # Na faixa externa a junta entre as metades desce em degrau ate a base do bumper:
    # a aba fica entre o topo da aba inferior (metade de baixo) e a parede da metade de cima.
    # Por dentro a PETG continua encostando em PETG em split_z (batente) -> compressao controlada.
    def rring(a, b, z0, z1, op, tg=None, name=None):
        A = box(cc, [out[0] + a, out[1] + a, z0, out[3] - a, out[4] - a, z1], NEW, name=name or 'tmpA').bodies.item(0)
        fillet(cc, vert_edges(A, lambda x, y: True), r_ext - a)
        Bi = box(cc, [out[0] + b, out[1] + b, z0 - 1, out[3] - b, out[4] - b, z1 + 1], NEW, name='tmpB').bodies.item(0)
        fillet(cc, vert_edges(Bi, lambda x, y: True), max(r_ext - b, 0.5))
        t = adsk.core.ObjectCollection.create(); t.add(Bi)
        ci = cc.features.combineFeatures.createInput(A, t); ci.operation = CUT; ci.isKeepToolBodies = False
        cc.features.combineFeatures.add(ci)
        if op == CUT:
            t = adsk.core.ObjectCollection.create(); t.add(A)
            for tb_ in tg:
                ci = cc.features.combineFeatures.createInput(tb_, t); ci.operation = CUT; ci.isKeepToolBodies = True
                cc.features.combineFeatures.add(ci)
            cc.features.removeFeatures.add(A)
            return None
        return A
    Ti_ = cc.bRepBodies.itemByName('Casca_PETG_Inferior'); Ts_ = cc.bRepBodies.itemByName('Casca_PETG_Superior')
    ji0, ji1 = reb, P('junta_int')                       # faixa da aba (a partir da face externa)
    jcan, jl, jb, jw, jt = P('junta_canal'), P('junta_folga'), P('junta_base'), P('junta_cordao_l'), P('junta_total')
    rring(ji0 - 0.1, ji1 + 0.1, bz0, split_z + 0.01, CUT, [Ti_])      # metade de baixo perde a faixa externa
    W = rring(ji0, ji1, bz0 + jcan, split_z + 0.02, NEW, name='tmpW')  # metade de cima ganha a parede
    t = adsk.core.ObjectCollection.create(); t.add(W)
    ci = cc.features.combineFeatures.createInput(Ts_, t); ci.operation = JOIN; ci.isKeepToolBodies = False
    cc.features.combineFeatures.add(ci)
    box(cc, [px1 - 0.5, usb_y - usb_w / 2 - cl, usb_zc - usb_h / 2 - cl, out[3] + 1, usb_y + usb_w / 2 + cl, usb_zc + usb_h / 2 + cl], CUT, [Ts_])
    box(cc, [usb_tip + 0.3, usb_y - P('plug_w') / 2, usb_zc - P('plug_h') / 2, out[3] + bump + 1, usb_y + P('plug_w') / 2, usb_zc + P('plug_h') / 2], CUT, [Ts_])
    F = rring(ji0 - 0.05, ji1 - jl, bz0, bz0 + jb, NEW, name='tmpF')
    jc = (ji0 + ji1) / 2
    Bd = rring(jc - jw / 2, jc + jw / 2, bz0 + jb - 0.01, bz0 + jt, NEW, name='tmpC')
    t = adsk.core.ObjectCollection.create(); t.add(F); t.add(Bd)
    ci = cc.features.combineFeatures.createInput(Bo, t); ci.operation = JOIN; ci.isKeepToolBodies = False
    cc.features.combineFeatures.add(ci)
    # arruelas de TPU sob a cabeca dos parafusos (vedam os furos)
    for x in [P('paraf_x1'), P('paraf_x2')]:
        for y in sy:
            w = cyl(cc, x, y, P('cabeca_d') / 2 - 0.1, out[2] + P('cabeca_p') - P('arruela_e'), out[2] + P('cabeca_p'), NEW).bodies.item(0)
            cyl(cc, x, y, 1.6, out[2], out[2] + P('cabeca_p') + 1, CUT, [w])
            w.name = 'Arruela_TPU'
    # pes de TPU: pino de pressao no rebaixo da cabeca (abaixo dela) + disco de apoio; tampam os furos
    for nm, ex in (('pe_d', '7.6 mm'), ('pe_h', '1.5 mm'), ('pe_interf', '0.2 mm')):
        if not up.itemByName(nm): up.add(nm, VI.createByString(ex), 'mm', 'pes de TPU nos furos dos parafusos')
    if not up.itemByName('cabeca_k'): up.add('cabeca_k', VI.createByString('1.65 mm'), 'mm', 'altura da cabeca ISO 7380 M3')
    livre = P('cabeca_p') - P('arruela_e') - P('cabeca_k')   # espaco abaixo da cabeca abaulada ISO 7380
    for x in [P('paraf_x1'), P('paraf_x2')]:
        for y in sy:
            pf = cyl(cc, x, y, P('pe_d') / 2, out[2] - P('pe_h'), out[2] + 0.01, NEW).bodies.item(0)
            cyl(cc, x, y, (P('cabeca_d') + P('pe_interf')) / 2, out[2], out[2] + livre - 0.05, JOIN, [pf])
            pf.name = 'Pe_TPU'

    G = box(cc, cav, NEW, name='Blindagem_Cobre_Kapton').bodies.item(0)
    box(cc, [cav[0] + al, cav[1] + al, cav[2] + al, cav[3] - al, cav[4] - al, cav[5] - al], CUT, [G])
    box(cc, [px1, usb_y - usb_w / 2 - 0.05, usb_zc - usb_h / 2 - 0.05, cav[3] + 0.5, usb_y + usb_w / 2 + 0.05, usb_zc + usb_h / 2 + 0.05], CUT, [G])
    for fy in [py0 + furo_borda + furo_d / 2, py1 - furo_borda - furo_d / 2]:
        cyl(cc, fx, fy, P('poste_d') / 2 + 0.25, cav[2] - 0.5, cav[2] + al + 0.5, CUT, [G])
    for fy, yw in nerv:
        y0n, y1n = (yw - 0.1, fy) if yw < fy else (fy, yw + 0.1)
        box(cc, [fx - wn / 2 - 0.25, y0n, cav[2] - 0.1, fx + wn / 2 + 0.25, y1n, pcb_z + 0.1], CUT, [G])


    # tampao do USB-C: TPU, peca separada presa por uma cordinha ancorada no bumper,
    # face interna com fita de cobre encostando na carcaca do conector
    tg, tf = P('tampa_folga'), P('tampa_flange')
    xb = out[3] + bump                      # face externa do bumper
    pw, ph = P('plug_w') - 0.1, P('plug_h') - 0.1
    box(cc, [usb_tip + 0.3 - 0.01, usb_y - (P('plug_w') + 0.8) / 2, usb_zc - (P('plug_h') + 0.8) / 2, xb + 0.01, usb_y + (P('plug_w') + 0.8) / 2, usb_zc + (P('plug_h') + 0.8) / 2], CUT, [Bo])
    T = box(cc, [usb_tip + 0.3, usb_y - pw / 2, usb_zc - ph / 2, xb + tg, usb_y + pw / 2, usb_zc + ph / 2], NEW, name='Tampao').bodies.item(0)
    box(cc, [usb_tip, usb_y - usb_w / 2, usb_zc - usb_h / 2, usb_tip + 0.31, usb_y + usb_w / 2, usb_zc + usb_h / 2], JOIN, [T])
    box(cc, [xb + tg, usb_y - pw / 2 - 2, bz0, xb + tg + tf, usb_y + pw / 2 + 2, bz1], JOIN, [T])   # v3h: flange com a altura do bumper (bz0..bz1)
    # cordinha: tira de TPU rente a face externa da flange (imprime deitada na mesa)
    ya = P('cord_ancora_y'); ce, ch = P('cord_e'), P('cord_h')
    x1 = xb + tg + tf
    box(cc, [x1 - ce, ya, bz0, x1, usb_y - pw / 2 - 2 + 0.01, bz0 + ch], JOIN, [T])
    # ancora: o tampao e peca separada. O pescoco da cordinha entra por um entalhe
    # aberto na borda inferior do bumper e a cabeca (T) fica num bolso na face interna.
    # Montado, a aba da metade inferior fecha o entalhe e a parede de PETG fecha o bolso:
    # a cordinha so sai abrindo o case.
    for nm, ex in (('ancora_p', '1.6 mm'), ('ancora_folga', '0.2 mm')):
        if not up.itemByName(nm): up.add(nm, VI.createByString(ex), 'mm', '')
    ap, af = P('ancora_p'), P('ancora_folga')
    xi = out[3] - reb                       # face interna do bumper (encosta no PETG)
    box(cc, [xi - 0.01, ya + 1 - af, bz0 - 0.01, xb + 0.01, ya + 3 + af, bz0 + ch + af], CUT, [Bo])
    # v3g (2026-12-15, escolha do usuario): cabeca em CAUDA DE ANDORINHA a 45 graus (antes T 7,6 x 7,4,
    # que pedia suporte no slicer). O tampao imprime com a face externa na mesa: a cabeca cresce a 45
    # graus a partir do pescoco (ancora_aba de cada lado em y e em z por ancora_rampa em x) e termina
    # num topo plano de ancora_topo. O bolso no bumper tem a mesma forma + ancora_folga; seu teto
    # inclinado tambem fica a 45 graus com o bumper deitado na base. Profundidade 2,9 de 4,5 mm.
    for nm, ex in (('ancora_aba', '2.2 mm'), ('ancora_rampa', '2.2 mm'), ('ancora_topo', '0.4 mm')):
        if not up.itemByName(nm): up.add(nm, VI.createByString(ex), 'mm', 'ancora cauda de andorinha do tampao (v3g)')
    fl, frx, tt = P('ancora_aba'), P('ancora_rampa'), P('ancora_topo')
    def rect_x(x, y0, y1, z0, z1):
        pi = cc.constructionPlanes.createInput(); pi.setByOffset(cc.yZConstructionPlane, VI.createByReal(cm(x)))
        pl = cc.constructionPlanes.add(pi); pl.isLightBulbOn = False
        sk = cc.sketches.add(pl)
        pts = [sk.modelToSketchSpace(adsk.core.Point3D.create(cm(x), cm(y), cm(z))) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]
        for i in range(4): sk.sketchCurves.sketchLines.addByTwoPoints(pts[i], pts[(i + 1) % 4])
        sk.isVisible = False
        return sk.profiles.item(0)
    def frustum(xa, ra, xb_, rb, op, target):
        li = cc.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        li.loftSections.add(rect_x(xa, *ra)); li.loftSections.add(rect_x(xb_, *rb)); li.isSolid = True
        tool = cc.features.loftFeatures.add(li).bodies.item(0)
        tc = adsk.core.ObjectCollection.create(); tc.add(tool)
        ci = cc.features.combineFeatures.createInput(target, tc); ci.operation = op; ci.isKeepToolBodies = False
        cc.features.combineFeatures.add(ci)
    xf = xi + 0.1 + tt + af
    box(cc, [xi - 0.01, ya + 1 - fl - af, bz0 - 0.01, xf, ya + 3 + fl + af, bz0 + ch + fl + af], CUT, [Bo])
    frustum(xf, (ya + 1 - fl - af, ya + 3 + fl + af, bz0 - 0.01, bz0 + ch + fl + af),
            xf + frx, (ya + 1 - af, ya + 3 + af, bz0 - 0.01, bz0 + ch + af), CUT, Bo)
    xt = xi + 0.1 + tt
    box(cc, [xt + frx - 0.05, ya + 1, bz0, x1 - ce + 0.01, ya + 3, bz0 + ch], JOIN, [T])     # pescoco (toca a cordinha)
    frustum(xt, (ya + 1 - fl, ya + 3 + fl, bz0, bz0 + ch + fl), xt + frx, (ya + 1, ya + 3, bz0, bz0 + ch), JOIN, T)
    box(cc, [xi + 0.1, ya + 1 - fl, bz0, xt, ya + 3 + fl, bz0 + ch + fl], JOIN, [T])          # topo plano
    T.name = 'Tampao_TPU'
    # v3f (2026-12-15, pedido do usuario): as cascas da v3 JA FORAM IMPRESSAS (v3b) e nao podem mudar.
    # So bumper e tampao mudam: abertura do bumper para cabos de capa usb_cabo_w x usb_cabo_h (12 x 7)
    # com bumper_furo_folga, dentro da altura original do bumper (bz0..bz1), base plana, sem suporte,
    # sem calco. (As pontes v3c/v3e, que cortavam as abas de PETG, foram desfeitas.)
    for nm in ('ponte_h', 'ponte_margem'):
        if up.itemByName(nm): up.itemByName(nm).deleteMe()
    for nm, ex in (('usb_cabo_w', '12 mm'), ('usb_cabo_h', '7 mm'), ('bumper_furo_folga', '0.3 mm'), ('tampa_folga_furo', '0.2 mm')):
        if not up.itemByName(nm): up.add(nm, VI.createByString(ex), 'mm', 'abertura USB no bumper (v3f)')
    fw = P('usb_cabo_w') + 2 * P('bumper_furo_folga'); fh = P('usb_cabo_h') + 2 * P('bumper_furo_folga')
    tw, th = fw - 2 * P('tampa_folga_furo'), fh - 2 * P('tampa_folga_furo')
    box(cc, [xi, usb_y - (P('plug_w') + 0.8) / 2 - 0.01, bz0, xb, usb_y + (P('plug_w') + 0.8) / 2 + 0.01, bz1], JOIN, [Bo])
    box(cc, [xi - 0.01, usb_y - fw / 2, usb_zc - fh / 2, xb + 0.01, usb_y + fw / 2, usb_zc + fh / 2], CUT, [Bo])
    tx0, tx1 = usb_tip + 0.3 - 0.01, xb + tg
    ty0, ty1 = usb_y - pw / 2 - 0.05, usb_y + pw / 2 + 0.05
    for bb_ in ([tx0, ty0, usb_zc - ph / 2 - 0.05, tx1, usb_y - tw / 2, usb_zc + ph / 2 + 0.05],
                [tx0, usb_y + tw / 2, usb_zc - ph / 2 - 0.05, tx1, ty1, usb_zc + ph / 2 + 0.05],
                [tx0, ty0, usb_zc - ph / 2 - 0.05, tx1, ty1, usb_zc - th / 2],
                [tx0, ty0, usb_zc + th / 2, tx1, ty1, usb_zc + ph / 2 + 0.05]):
        box(cc, bb_, CUT, [T])



    # textura de pegada: gomos verticais no bumper (laterais e fundo, nao na face do USB)
    # e (v3) sulcos transversais nas faces externas de PETG (topo e base)
    gh, gw, gp = P('grip_h'), P('grip_w'), P('grip_p')
    Bb = cc.bRepBodies.itemByName('Bumper_TPU')
    def ribs(lo, hi, n_step, make):
        n = int((hi - lo - gw) // n_step) + 1
        off = (hi - lo - gw - (n - 1) * n_step) / 2
        for i in range(n): make(lo + off + i * n_step)
    xa, xz = out[0] + r_ext + 3, out[3] - r_ext - 3
    ribs(xa, xz, gp, lambda x: box(cc, [x, out[1] - bump - gh, bz0, x + gw, out[1] - bump + 0.01, bz1], JOIN, [Bb]))
    ribs(xa, xz, gp, lambda x: box(cc, [x, out[4] + bump - 0.01, bz0, x + gw, out[4] + bump + gh, bz1], JOIN, [Bb]))
    ribs(out[1] + r_ext + 3, out[4] - r_ext - 3, gp, lambda y: box(cc, [out[0] - bump - gh, y, bz0, out[0] - bump + 0.01, y + gw, bz1], JOIN, [Bb]))
    rh, rw2, rp2 = P('relevo_h'), P('relevo_w'), P('relevo_p')
    Ts, Ti = cc.bRepBodies.itemByName('Casca_PETG_Superior'), cc.bRepBodies.itemByName('Casca_PETG_Inferior')
    mrg = P('paraf_borda') + P('cabeca_d') / 2 + 1
    ya2, yz2 = out[1] + mrg, out[4] - mrg
    n = int((out[3] - out[0] - 16 - rw2) // rp2) + 1
    off = (out[3] - out[0] - 16 - rw2 - (n - 1) * rp2) / 2
    for nm, ex in (('etiqueta_l', '31 mm'), ('etiqueta_p', '0.4 mm')):
        if not up.itemByName(nm): up.add(nm, VI.createByString(ex), 'mm', 'rebaixo da etiqueta QR no fundo')
    Le, cx_e = P('etiqueta_l'), (out[0] + out[3]) / 2
    # v3b (2026-12-14, pedido do usuario): sulcos terminam sulco_margem (2 mm) antes do rebaixo das cabecas
    # dos parafusos (antes 1 mm: tocava). Mesmo comprimento nas duas cascas.
    if not up.itemByName('sulco_margem'): up.add('sulco_margem', VI.createByString('2 mm'), 'mm', 'material entre o fim dos sulcos e o rebaixo dos parafusos')
    ya2, yz2 = out[1] + P('paraf_borda') + P('cabeca_d') / 2 + P('sulco_margem'), out[4] - P('paraf_borda') - P('cabeca_d') / 2 - P('sulco_margem')
    # v3 (2026-12-14, escolha do usuario): sem nervuras salientes. A face externa de PETG sobe relevo_h
    # (ate o topo das antigas nervuras; altura total igual a v2) e os SULCOS ficam nos espacos ENTRE as
    # antigas nervuras (as nervuras viram as faixas lisas). Face plana na mesa -> imprime sem suporte.
    def grossa(body, z, sgn):
        fc = None
        for f in body.faces:
            pl = adsk.core.Plane.cast(f.geometry)
            if pl and abs(pl.normal.z) > 0.999 and abs(f.pointOnFace.z * 10 - z) < 1e-3 and f.evaluator.getNormalAtPoint(f.pointOnFace)[1].z * sgn > 0:
                if fc is None or f.area > fc.area: fc = f
        inp = cc.features.extrudeFeatures.createInput(fc, JOIN)
        inp.setDistanceExtent(False, VI.createByReal(cm(rh)))
        inp.participantBodies = [body]
        cc.features.extrudeFeatures.add(inp)
        bb = body.boundingBox
        print('face', 'sup' if sgn > 0 else 'inf', round(bb.maxPoint.z * 10, 2) if sgn > 0 else round(bb.minPoint.z * 10, 2))
    grossa(Ts, out[5], +1)
    grossa(Ti, out[2], -1)
    xs_s = [out[0] + 8 + off + i * rp2 for i in range(n)]
    xs_i = [x for x in xs_s if not (x + rw2 > cx_e - Le / 2 - 1.5 and x < cx_e + Le / 2 + 1.5)]   # fundo: livre na etiqueta
    for xs, body, z0, z1 in ((xs_s, Ts, out[5], out[5] + rh + 0.01), (xs_i, Ti, out[2] - rh - 0.01, out[2])):
        for xa_, xb_ in zip(xs, xs[1:]):
            if xb_ - xa_ > rp2 + 0.01: continue          # nao abre sulco atravessando a area da etiqueta
            box(cc, [xa_ + rw2, ya2, z0, xb_, yz2, z1], CUT, [body])
    # rebaixo liso para etiqueta de identificacao (QR) no fundo, centrado (medido da nova face)
    box(cc, [cx_e - Le / 2, usb_y - Le / 2, out[2] - rh - 0.01, cx_e + Le / 2, usb_y + Le / 2, out[2] - rh + P('etiqueta_p')], CUT, [Ti])

    # tampao: cantos externos da flange arredondados (tampa_raio), exceto o canto
    # onde nasce a cordinha; depois a borda da face externa (tampa_raio_face)
    for nm, ex in (('tampa_raio', '2 mm'), ('tampa_raio_face', '0.35 mm')):
        if not up.itemByName(nm): up.add(nm, VI.createByString(ex), 'mm', '')
    Bb = cc.bRepBodies.itemByName('Tampao_TPU')
    yL, yR = usb_y - (pw / 2 + 2), usb_y + (pw / 2 + 2)
    zt = bz1
    near = lambda a, b: abs(a - b) < 1e-3
    cantos = adsk.core.ObjectCollection.create()
    for e in Bb.edges:
        a, b = e.startVertex.geometry, e.endVertex.geometry
        if not (near(a.y, b.y) and near(a.z, b.z)) or near(a.x, b.x): continue
        if not near(max(a.x, b.x) * 10, x1) or min(a.x, b.x) * 10 < xb + tg - 1e-3: continue
        y, z = a.y * 10, a.z * 10
        if (near(z, zt) and (near(y, yL) or near(y, yR))) or (near(z, bz0) and near(y, yR)):
            cantos.add(e)
    fi = cc.features.filletFeatures.createInput()
    fi.addConstantRadiusEdgeSet(cantos, VI.createByReal(cm(P('tampa_raio'))), False)
    cc.features.filletFeatures.add(fi)
    face = None
    for fc in Bb.faces:
        pl = adsk.core.Plane.cast(fc.geometry)
        if pl and abs(abs(pl.normal.x) - 1) < 1e-6 and near(fc.pointOnFace.x * 10, x1):
            face = fc
    borda = adsk.core.ObjectCollection.create()
    for e in face.edges: borda.add(e)
    fi = cc.features.filletFeatures.createInput()
    fi.addConstantRadiusEdgeSet(borda, VI.createByReal(cm(P('tampa_raio_face'))), False)
    cc.features.filletFeatures.add(fi)

    # almofadas de TPU 95A: placa fina + nervuras finas que flexionam (amortecem)
    comp, pb, rw, rp = P('compressao'), P('almof_base'), P('nervura_l'), P('nervura_passo')
    ix0, iy0, iz0 = cav[0] + al, cav[1] + al, cav[2] + al
    iy1, iz1 = cav[4] - al, cav[5] - al
    JOINp = adsk.fusion.FeatureOperations.JoinFeatureOperation
    def pad(nm, bb, ax, sgn, along):
        # ax: eixo normal (0=x,1=y,2=z); sgn: +1 se a parede esta no lado menor; along: eixo em que as nervuras se repetem
        lo, hi = list(bb[:3]), list(bb[3:])
        plate_lo, plate_hi = lo[:], hi[:]
        if sgn > 0: plate_hi[ax] = lo[ax] + pb
        else: plate_lo[ax] = hi[ax] - pb
        body = box(cc, plate_lo + plate_hi, NEW, name=nm).bodies.item(0)
        n = int((hi[along] - lo[along] - rw) // rp) + 1
        off = (hi[along] - lo[along] - rw - (n - 1) * rp) / 2
        for i in range(n):
            r_lo, r_hi = lo[:], hi[:]
            r_lo[along] = lo[along] + off + i * rp; r_hi[along] = r_lo[along] + rw
            box(cc, r_lo + r_hi, JOINp, [body])
        return body
    pad('Almofada_base_1', [5, 3, iz0, 25, ssd_l - 3, comp], 2, +1, 0)
    pad('Almofada_base_2', [75, 3, iz0, 95, ssd_l - 3, comp], 2, +1, 0)
    pad('Almofada_topo_1', [5, 3, ssd_e - comp, 25, ssd_l - 3, iz1], 2, -1, 0)
    pad('Almofada_topo_2', [75, 3, ssd_e - comp, 95, ssd_l - 3, iz1], 2, -1, 0)
    pad('Almofada_lado_1', [15, iy0, 1.5, 85, comp, ssd_e - 1.5], 1, +1, 0)
    pad('Almofada_lado_2', [15, ssd_l - comp, 1.5, 85, iy1, ssd_e - 1.5], 1, -1, 0)
    pad('Almofada_fundo', [ix0, 10, 1.5, comp, ssd_l - 10, ssd_e - 1.5], 0, +1, 1)

    # cores para facilitar a identificacao
    lib = [l for l in app.materialLibraries if 'Appearance' in l.name][0]
    def find(*keys):
        for a in lib.appearances:
            if all(k in a.name.lower() for k in keys): return a
    def local(a, nome=None):
        nome = nome or a.name
        return design.appearances.itemByName(nome) or design.appearances.addByCopy(a, nome)
    lar = design.appearances.itemByName('TPU laranja')
    if not lar:
        lar = local(find('rubber'), 'TPU laranja')
        for i in range(lar.appearanceProperties.count):
            cp = adsk.core.ColorProperty.cast(lar.appearanceProperties.item(i))
            if cp and cp.value and 'color' in cp.name.lower():
                cp.value = adsk.core.Color.create(255, 120, 0, 255); break
    cores = {'Bumper_TPU': lar, 'Tampao_TPU': lar, 'Blindagem_Cobre_Kapton': local(find('copper')),
             'Casca_PETG_Superior': local(find('plastic', 'translucent')), 'Casca_PETG_Inferior': local(find('plastic', 'matte'))}
    for b in cc.bRepBodies:
        if b.name in cores: b.appearance = cores[b.name]
        if b.name.startswith('Almofada') or b.name in ('Junta_TPU', 'Arruela_TPU') or b.name.startswith('Pe_TPU'): b.appearance = lar

    app.activeViewport.fit()
    print('externo (mm):', [round(out[3] - out[0], 1), round(out[4] - out[1], 1), round(out[5] - out[2], 1)])
    print('com bumper (mm):', [round(out[3] - out[0] + 2 * bump, 1), round(out[4] - out[1] + 2 * bump, 1), round(out[5] - out[2], 1)])
    print('cavidade (mm):', [round(v, 2) for v in cav])
    print('usb ponta x', usb_tip, 'face ext. parede x', out[3])
    for b in cc.bRepBodies: print(b.name, round(b.volume, 2), 'cm3')
