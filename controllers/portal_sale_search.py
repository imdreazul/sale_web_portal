# controllers/portal_sale_search.py
from odoo import http
from odoo.http import request

class PortalSaleSearch(http.Controller):

    @http.route(['/my/search/partner'], type='json', auth='user', website=True)
    def search_partner(self, q="", limit=20):
        res = request.env['res.partner'].sudo().name_search(q or "", operator='ilike', limit=limit)
        return [{'id': rid, 'name': name} for rid, name in res]

    @http.route(['/my/search/product'], type='json', auth='user', website=True)
    def search_product(self, q="", limit=20):
        # Variants for sale.order.line.product_id
        res = request.env['product.product'].sudo().name_search(q or "", operator='ilike', limit=limit)
        return [{'id': rid, 'name': name} for rid, name in res]

    @http.route(['/my/search/uom'], type='json', auth='user', website=True)
    def search_uom(self, q="", limit=20):
        res = request.env['uom.uom'].sudo().name_search(q or "", operator='ilike', limit=limit)
        return [{'id': rid, 'name': name} for rid, name in res]
