-- Cuadre de stock y montos del flujo de compras (ERPNext v16, MariaDB).
-- Solo SELECT: no modifica nada. Cada fila es una verificacion; descuadres = 0 significa que cuadra.
-- Se corre despues de cada flujo (pedido, recepcion, factura) desde tests/api/test_cuadre_sql.py.

-- 1. El stock de cada articulo y bodega (Bin) es la suma de sus movimientos vigentes (Stock Ledger Entry).
SELECT '1 stock: Bin = suma de movimientos' AS verificacion, COUNT(*) AS descuadres FROM (
    SELECT b.item_code, b.warehouse
    FROM `tabBin` b
    LEFT JOIN (
        SELECT item_code, warehouse, SUM(actual_qty) AS qty
        FROM `tabStock Ledger Entry`
        WHERE is_cancelled = 0
        GROUP BY item_code, warehouse
    ) s ON s.item_code = b.item_code AND s.warehouse = b.warehouse
    WHERE ABS(b.actual_qty - COALESCE(s.qty, 0)) > 0.001
) t;

-- 2. El total de cada pedido presentado es la suma de sus lineas, y el total general suma impuestos.
SELECT '2 montos: total del pedido = suma de lineas' AS verificacion, COUNT(*) AS descuadres FROM (
    SELECT po.name
    FROM `tabPurchase Order` po
    JOIN `tabPurchase Order Item` i ON i.parent = po.name
    WHERE po.docstatus = 1
    GROUP BY po.name, po.total, po.grand_total, po.total_taxes_and_charges
    HAVING ABS(po.total - SUM(i.amount)) > 0.01
        OR ABS(po.grand_total - po.total - po.total_taxes_and_charges) > 0.01
) t;

-- 3. La cantidad recibida de cada linea del pedido es la suma de sus recepciones presentadas.
SELECT '3 recepcion: recibido del pedido = suma de recepciones' AS verificacion, COUNT(*) AS descuadres FROM (
    SELECT i.name
    FROM `tabPurchase Order Item` i
    JOIN `tabPurchase Order` po ON po.name = i.parent AND po.docstatus = 1
    LEFT JOIN (
        SELECT ri.purchase_order_item, SUM(ri.qty) AS qty
        FROM `tabPurchase Receipt Item` ri
        WHERE ri.docstatus = 1
        GROUP BY ri.purchase_order_item
    ) r ON r.purchase_order_item = i.name
    WHERE ABS(i.received_qty - COALESCE(r.qty, 0)) > 0.001
) t;

-- 4. El monto facturado de cada linea del pedido es la suma de sus facturas presentadas.
SELECT '4 factura: facturado del pedido = suma de facturas' AS verificacion, COUNT(*) AS descuadres FROM (
    SELECT i.name
    FROM `tabPurchase Order Item` i
    JOIN `tabPurchase Order` po ON po.name = i.parent AND po.docstatus = 1
    LEFT JOIN (
        SELECT vi.po_detail, SUM(vi.amount) AS monto
        FROM `tabPurchase Invoice Item` vi
        WHERE vi.docstatus = 1
        GROUP BY vi.po_detail
    ) v ON v.po_detail = i.name
    WHERE ABS(i.billed_amt - COALESCE(v.monto, 0)) > 0.01
) t;

-- 5. Cada recepcion presentada dejo en el libro de stock exactamente lo que dice.
SELECT '5 stock: recepcion = movimiento en el libro' AS verificacion, COUNT(*) AS descuadres FROM (
    SELECT pr.name
    FROM `tabPurchase Receipt` pr
    JOIN `tabPurchase Receipt Item` ri ON ri.parent = pr.name
    LEFT JOIN (
        SELECT voucher_no, SUM(actual_qty) AS qty
        FROM `tabStock Ledger Entry`
        WHERE voucher_type = 'Purchase Receipt' AND is_cancelled = 0
        GROUP BY voucher_no
    ) s ON s.voucher_no = pr.name
    WHERE pr.docstatus = 1
    GROUP BY pr.name, s.qty
    HAVING ABS(SUM(ri.stock_qty) - COALESCE(s.qty, 0)) > 0.001
) t;

-- 6. Una recepcion cancelada no deja movimientos vigentes en el libro de stock.
SELECT '6 stock: recepcion cancelada sin movimientos vigentes' AS verificacion, COUNT(*) AS descuadres FROM (
    SELECT s.name
    FROM `tabStock Ledger Entry` s
    JOIN `tabPurchase Receipt` pr ON pr.name = s.voucher_no
    WHERE s.voucher_type = 'Purchase Receipt' AND s.is_cancelled = 0 AND pr.docstatus = 2
) t;

-- 7. Cada comprobante contable vigente esta balanceado: debe = haber.
SELECT '7 contabilidad: debe = haber por comprobante' AS verificacion, COUNT(*) AS descuadres FROM (
    SELECT voucher_no
    FROM `tabGL Entry`
    WHERE is_cancelled = 0
    GROUP BY voucher_no
    HAVING ABS(SUM(debit) - SUM(credit)) > 0.01
) t;

-- Cobertura: cuantas filas examinan las verificaciones de arriba. Si alguna fuera 0, un "0 descuadres" no probaria nada.
SELECT 'cobertura' AS verificacion,
    (SELECT COUNT(*) FROM `tabBin`) AS bins,
    (SELECT COUNT(*) FROM `tabStock Ledger Entry` WHERE is_cancelled = 0) AS movimientos_vigentes,
    (SELECT COUNT(*) FROM `tabPurchase Order` WHERE docstatus = 1) AS pedidos_presentados,
    (SELECT COUNT(*) FROM `tabPurchase Receipt` WHERE docstatus = 1) AS recepciones_presentadas,
    (SELECT COUNT(*) FROM `tabPurchase Receipt` WHERE docstatus = 2) AS recepciones_canceladas,
    (SELECT COUNT(*) FROM `tabPurchase Invoice` WHERE docstatus = 1) AS facturas_presentadas,
    (SELECT COUNT(DISTINCT voucher_no) FROM `tabGL Entry` WHERE is_cancelled = 0) AS comprobantes_contables,
    -- enlaces reales: lineas de pedido con algo recibido o facturado. Si fueran 0, los checks 3 y 4 compararian 0 con 0.
    (SELECT COUNT(*) FROM `tabPurchase Order Item` WHERE docstatus = 1 AND received_qty > 0) AS lineas_con_recepcion,
    (SELECT COUNT(*) FROM `tabPurchase Order Item` WHERE docstatus = 1 AND billed_amt > 0) AS lineas_facturadas;
