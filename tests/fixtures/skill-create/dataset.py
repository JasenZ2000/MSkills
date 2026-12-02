def convert(records, class_ids):
    for row in records:
        x0, y0, x1, y1 = row["box_xyxy"]
        if x1 <= x0 or y1 <= y0:
            raise ValueError("degenerate box")
        yield {"id": class_ids[row["label"]], "box_xywh": [x0, y0, x1-x0, y1-y0]}
