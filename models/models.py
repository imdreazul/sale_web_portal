from odoo import http
from odoo.http import request

class PortalSaleOrder(http.Controller):

    @http.route(['/my/orders/create'], type='http', auth='user', website=True)
    def portal_create_order_form(self, **post):
        """Render the sale order creation form"""
        # Optionally pass products, customers, pricelists, etc.
        products = request.env['product.product'].sudo().search([])
        return request.render('your_module.portal_create_sale_order_form', {
            'products': products,
        })

    @http.route(['/my/orders/create/submit'], type='http', auth='user', methods=['POST'], website=True, csrf=True)
    def portal_create_order_submit(self, **post):
        """Handle form submission and create sale order"""
        # Create order
        partner = request.env.user.partner_id
        order_vals = {
            'partner_id': partner.id,
            'order_line': [(0, 0, {
                'product_id': int(post.get('product_id')),
                'product_uom_qty': float(post.get('quantity')),
            })],
        }
        new_order = request.env['sale.order'].sudo().create(order_vals)
        return request.redirect('/my/orders/%s' % new_order.id)
