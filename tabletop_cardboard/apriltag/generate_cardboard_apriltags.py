#!/usr/bin/env python3
"""Generate and validate 80 mm tag36h11 labels for tabletop cardboard."""
from __future__ import annotations
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
import cv2
import numpy as np
import yaml
from PIL import Image, ImageDraw
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pupil_apriltags import Detector

MM = 72 / 25.4
TAG_MM = 80.0
LABEL_MM = 100.0
EDGE_MARGIN_MM = 0.0   # labels attached flush with the board corners (user, 2026-10-14)
BOARDS = [('cardboard30x60', 600.0, 300.0, list(range(100, 104))),
          ('cardboard40x80', 800.0, 400.0, list(range(104, 108)))]
POSITIONS = [('top_left', -1, 1), ('top_right', 1, 1),
             ('bottom_right', 1, -1), ('bottom_left', -1, -1)]


def bitmap(tag_id):
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)
    inner = cv2.aruco.generateImageMarker(dictionary, tag_id, 8, borderBits=1)
    # Match the official image orientation, as in this repository's cube and
    # AprilGrid generators. OpenCV emits the same code rotated by 180 degrees.
    return np.pad(np.rot90(inner, 2), 1, constant_values=255)


def tag_svg(bits):
    cells = '\n'.join(f'<rect x="{x}" y="{y}" width="1" height="1"/>'
                      for y, x in np.argwhere(bits == 0))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" width="100mm" height="100mm" '
            'viewBox="0 0 10 10" shape-rendering="crispEdges">\n'
            '<rect width="10" height="10" fill="white"/>\n'
            f'<g fill="black">{cells}</g>\n'
            '<rect x="0.01" y="0.01" width="9.98" height="9.98" '
            'fill="none" stroke="black" stroke-width="0.02"/>\n</svg>\n')


def draw_tag(pdf, tag_id, x, y):
    pdf.setFillColorRGB(1, 1, 1)
    pdf.rect(x*MM, y*MM, LABEL_MM*MM, LABEL_MM*MM, fill=1, stroke=0)
    pdf.setFillColorRGB(0, 0, 0)
    for row, col in np.argwhere(bitmap(tag_id) == 0):
        pdf.rect((x+col*10)*MM, (y+(9-row)*10)*MM, 10*MM, 10*MM, fill=1, stroke=0)
    # Continuous 0.2 mm cutting frame, inside the 100 mm label boundary.
    pdf.setStrokeColorRGB(0, 0, 0)
    pdf.setLineWidth(.2*MM)
    pdf.rect((x+.1)*MM, (y+.1)*MM, (LABEL_MM-.2)*MM,
             (LABEL_MM-.2)*MM, fill=0, stroke=1)



def print_pdf(path):
    pdf = canvas.Canvas(str(path), pagesize=A4, pageCompression=1, invariant=1)
    pdf.setTitle('Tabletop cardboard | tag36h11 | 80 mm black square / 100 mm label')
    pdf.setAuthor('robot-assets')
    pages = []
    for name, length, width, ids in BOARDS:
        for pair in (ids[:2], ids[2:]):
            pdf.setFillColorRGB(0,0,0)
            pdf.setFont('Helvetica-Bold', 12)
            pdf.drawCentredString(105*MM, 283*MM, f'{name} | tag36h11 | IDs {pair[0]}, {pair[1]}')
            pdf.setFont('Helvetica', 9)
            pdf.drawCentredString(105*MM, 276*MM, 'Print at 100% / Actual size. Disable Fit / Shrink to page.')
            for tag_id, y in zip(pair, (158, 35)):
                draw_tag(pdf, tag_id, 55, y)
                pos = POSITIONS[ids.index(tag_id)][0]
                pdf.setFillColorRGB(0,0,0)
                pdf.setFont('Helvetica', 9)
                pdf.drawCentredString(105*MM,(y+106)*MM, f'ID {tag_id} | {pos} | this edge toward board +Y')
                pdf.drawCentredString(105*MM,(y-7)*MM, 'Black square 80 mm | full white label 100 mm')
            pdf.setStrokeColorRGB(0,0,0)
            pdf.setLineWidth(.7)
            pdf.line(55*MM,18*MM,155*MM,18*MM)
            for x in (55,155):pdf.line(x*MM,16*MM,x*MM,20*MM)
            pdf.setFont('Helvetica',8)
            pdf.drawCentredString(105*MM,12*MM,'100 mm scale check | cut along outer black frame; retain white margin')
            pdf.showPage();pages.append(pair)
    pdf.save()
    return pages


def layout_svg(path, name, length, width, ids):
    # Schematic at 1 SVG unit/mm; the A4 PDF is the label-printing master.
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{length+40}mm" height="{width+90}mm" viewBox="-20 -45 {length+40} {width+90}">',
             '<rect x="-20" y="-45" width="100%" height="100%" fill="white"/>',
             f'<text x="0" y="-25" font-size="10">{name}: {length:g} x {width:g} mm | layout only</text>',
             f'<rect x="0" y="0" width="{length}" height="{width}" fill="#dfc99f" stroke="black" stroke-width="1"/>',
             f'<text x="{length/2}" y="{width/2}" text-anchor="middle" font-size="11">Keep contact path clear of labels</text>']
    for tag_id, (label,sx,sy) in zip(ids,POSITIONS):
        x = EDGE_MARGIN_MM if sx<0 else length-EDGE_MARGIN_MM-LABEL_MM
        y = EDGE_MARGIN_MM if sy>0 else width-EDGE_MARGIN_MM-LABEL_MM
        parts.append(f'<rect x="{x}" y="{y}" width="100" height="100" fill="white" stroke="black" stroke-width="0.2"/>')
        for row,col in np.argwhere(bitmap(tag_id)==0):
            parts.append(f'<rect x="{x+10*col}" y="{y+10*row}" width="10" height="10" fill="black"/>')
        parts.append(f'<text x="{x+50}" y="{y+112}" text-anchor="middle" font-size="8">ID {tag_id}</text>')
    parts += [f'<text x="0" y="{width+27}" font-size="9">Origin: top-face centre. +X right (long edge); +Y up; +Z outward.</text>',
              f'<text x="0" y="{width+40}" font-size="9">White-label edges flush with the cardboard edges (0 mm). All tag image tops point to +Y.</text>', '</svg>']
    path.write_text('\n'.join(parts)+'\n')


def layout_config():
    result = dict(schema_version='1.0', family='tag36h11', detector_tag_size_m=.08,
                  full_label_size_m=.1, white_border_each_side_m=.01,
                  board_edge_to_label_edge_m=EDGE_MARGIN_MM/1000, status='attached_flush_not_measured',
                  object_frame={'origin':'geometric centre of the tagged top face',
                                'axes':'+X long edge right; +Y short edge up in layout; +Z out of top face'},
                  tag_frame='AprilTag detector: +x image right, +y image down, +z into the printed face',
                  tag_image_orientation='top edge toward board +Y for all IDs',
                  board_thickness_m=None, tag_paper_thickness_m=None,
                  measured_detector_tag_size_m=None, specimens=[])
    for name,length,width,ids in BOARDS:
        spec=dict(id=name, nominal_top_face_dimensions_m=[length/1000,width/1000],
                  actual_dimensions_m=None, attachment_status='attached_flush_corners_reported_by_user', tags=[])
        for tag_id,(position,sx,sy) in zip(ids,POSITIONS):
            x=sx*(length/2-EDGE_MARGIN_MM-LABEL_MM/2)/1000
            y=sy*(width/2-EDGE_MARGIN_MM-LABEL_MM/2)/1000
            spec['tags'].append(dict(id=tag_id,position=position,
                nominal_center_m=[x,y,0.0],
                T_board_tag_nominal=[[1,0,0,x],[0,-1,0,y],[0,0,-1,0],[0,0,0,1]],
                T_board_tag_measured=None))
        result['specimens'].append(spec)
    return result


def validate(output, pdf, pages):
    detector=Detector(families='tag36h11',nthreads=2,quad_decimate=1.0)
    report={'family':'tag36h11','physical_print_verified':False,'tags':[], 'pdf_pages':[]}
    for tag_id in range(100,108):
        path=output/f'tag36h11_id{tag_id}_tag80mm_full100mm.png'
        image=np.asarray(Image.open(path).convert('L'))
        found=detector.detect(image,estimate_tag_pose=True,camera_params=(1000,1000,500,500),tag_size=.08)
        assert len(found)==1 and found[0].tag_id==tag_id and found[0].hamming==0
        # Canonical official bitmap must decode upright, not merely to the right ID.
        assert np.allclose(found[0].pose_R,np.eye(3),atol=.015)
        svg=(output/f'tag36h11_id{tag_id}_tag80mm_full100mm.svg').read_text()
        assert 'width="100mm" height="100mm"' in svg
        report['tags'].append(dict(id=tag_id,hamming=0,orientation='upright_verified'))
    with tempfile.TemporaryDirectory() as tmp:
        prefix=Path(tmp)/'page'
        subprocess.run(['pdftoppm','-r','150','-png',str(pdf),str(prefix)],check=True,capture_output=True)
        rendered=sorted(Path(tmp).glob('page-*.png'))
        assert len(rendered)==len(pages)
        for idx,(path,ids) in enumerate(zip(rendered,pages),1):
            image=np.asarray(Image.open(path).convert('L'))
            found=detector.detect(image)
            found=[d for d in found if d.hamming==0]
            assert sorted(d.tag_id for d in found)==ids
            sides={int(d.tag_id):float(np.linalg.norm(np.roll(d.corners,-1,axis=0)-d.corners,axis=1).mean()*25.4/150) for d in found}
            assert all(abs(s-TAG_MM)<.4 for s in sides.values()),sides
            report['pdf_pages'].append(dict(page=idx,ids=ids,rasterized_black_square_mm=sides))
    (output/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parent/'generated')
    a=ap.parse_args();a.output_dir.mkdir(parents=True,exist_ok=True)
    for tag_id in range(100,108):
        stem=a.output_dir/f'tag36h11_id{tag_id}_tag80mm_full100mm'
        bits=bitmap(tag_id)
        stem.with_suffix('.svg').write_text(tag_svg(bits))
        label=Image.fromarray(bits).resize((1000,1000),Image.Resampling.NEAREST)
        ImageDraw.Draw(label).rectangle((0,0,999,999),outline=0,width=2)
        label.save(stem.with_suffix('.png'),dpi=(254,254))
    pdf=a.output_dir/'cardboard_tag36h11_tag80mm_A4.pdf'
    pages=print_pdf(pdf)
    for name,length,width,ids in BOARDS:layout_svg(a.output_dir/f'{name}_layout.svg',name,length,width,ids)
    (a.output_dir/'cardboard_tag_layout.yaml').write_text(yaml.safe_dump(layout_config(),sort_keys=False))
    report=validate(a.output_dir,pdf,pages)
    print(f'Validated {len(report["tags"])} tags and {len(report["pdf_pages"])} A4 pages: {pdf}')

if __name__=='__main__':main()
