from odoo import http, _
from odoo.http import request
from odoo.addons.sale.controllers import portal
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class CustomerPortalInherit(CustomerPortal):
    @http.route(['/my/orders', '/my/orders/page/<int:page>'], type='http', auth="user", website=True)
    def portal_my_orders(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        values = self._prepare_portal_layout_values()
        partner = request.env.user.partner_id

        # custom domain
        domain = self._prepare_orders_domain(partner)

        Order = request.env['sale.order']
        order_count = Order.search_count(domain)

        # pagination
        pager = portal_pager(
            url="/my/orders",
            total=order_count,
            page=page,
            step=self._items_per_page,  # Odoo default (20)
        )

        orders = Order.search(domain, order="date_order desc", limit=self._items_per_page, offset=pager['offset'])

        values.update({
            'orders': orders,
            'pager': pager,
            'page_name': 'order',
        })
        return request.render("sale_web_portal.portal_my_orders_inherit", values)

    def _prepare_orders_domain(self, partner):
        """ Show Draft, Sent, Sale, Done orders but hide Cancel """
        return [
            ('message_partner_ids', 'child_of', [partner.commercial_partner_id.id]),
            ('state', 'in', ['draft', 'sent', 'sale', 'done']),
        ]


class PortalSaleOrder(http.Controller):

    @http.route('/my/order/create', type='http', website=True)
    def create_sale_order_form(self, **kwargs):
        # customers = request.env['res.partner'].sudo().search([('customer_rank', '>', 0)])
        customers = request.env['res.partner'].sudo().search([('customer_rank', '>', 0)])
        print("Customers", customers)
        products = request.env['product.product'].sudo().search([('sale_ok', '=', True)])
        # teams = request.env['crm.team'].sudo().search([])
        return request.render('sale_web_portal.create_sale_order_form_views', {
            'customers': customers,
            'products': products,
            # 'teams': teams,
        })

    @http.route('/my/sale_order/submit', type='http', auth='user', website=True, csrf=True)
    def submit_sale_order(self, **post):
        customer_id = post.get('customer_id')
        # team_id = post.get('team_id')

        # Use request.httprequest.form.getlist() to retrieve multiple values properly
        product_ids = request.httprequest.form.getlist('product_id[]')
        quantities = request.httprequest.form.getlist('qty[]')
        price_units = request.httprequest.form.getlist('price_unit[]')

        if not customer_id or not product_ids or not quantities or not price_units:
            return request.redirect('/my/order/create?error=Missing+data')

        try:
            sale_order_lines = []
            for i in range(len(product_ids)):  # Ensure all lines are processed
                if product_ids[i] and quantities[i] and price_units[i]:  # Prevent empty values
                    sale_order_lines.append((0, 0, {
                        'product_id': int(product_ids[i]),
                        'product_uom_qty': float(quantities[i]),
                        'price_unit': float(price_units[i]),
                    }))

            if not sale_order_lines:
                return request.redirect('/my/order/create?error=No+valid+order+lines')

            # Get the current user (logged-in user)
            user_id = request.env.user.id
            default_user = request.env['res.users'].sudo().browse(user_id)

            # Create the sale order with all order lines
            sale_order = request.env['sale.order'].sudo().create({
                'partner_id': int(customer_id),
                'user_id': default_user.id,
                # 'team_id': int(team_id) if team_id else None,
                # 'state': "sale",
                'order_line': sale_order_lines,
            })

            # return request.redirect('/my/orders')
            return request.redirect(sale_order.get_portal_url())
        except Exception as e:
            return request.redirect('/my/order/create?error=%s' % str(e))


class PortalSaleOrderInherit(portal.CustomerPortal):

    def _get_searchbar_inputs(self):
        # Extend with "stage" and "product"
        res = super()._get_searchbar_inputs()
        res.update({
            'stage': {'label': _('Stage'), 'order': 'state', 'input': 'stage'},
            'product': {'label': _('Product'), 'order': 'order_line.product_id', 'input': 'product'},
        })
        return res

    def _prepare_sale_portal_rendering_values(
        self, page=1, date_begin=None, date_end=None, sortby=None, quotation_page=False,
        search="", search_in="name", **kwargs
    ):
        SaleOrder = request.env['sale.order']
        if not sortby:
            sortby = 'date'

        partner = request.env.user.partner_id
        values = self._prepare_portal_layout_values()

        if quotation_page:
            url = "/my/quotes"
            domain = self._prepare_quotations_domain(partner)
        else:
            url = "/my/orders"
            domain = self._prepare_orders_domain(partner)

        # Sorting
        searchbar_sortings = self._get_sale_searchbar_sortings()
        sort_order = searchbar_sortings[sortby]['order']

        # Date filter
        if date_begin and date_end:
            domain += [('create_date', '>=', date_begin), ('create_date', '<=', date_end)]

        # Search filter
        if search and search_in:
            if search_in == 'name':
                domain.append(('name', 'ilike', search))
            elif search_in == 'stage':
                domain.append(('state', 'ilike', search))
            elif search_in == 'partner':
                domain.append(('partner_id.name', 'ilike', search))
            elif search_in == 'product':
                domain.append(('order_line.product_id.name', 'ilike', search))

        # Pager
        pager_values = portal_pager(
            url=url,
            total=SaleOrder.search_count(domain),
            page=page,
            step=self._items_per_page,
            url_args={
                'date_begin': date_begin,
                'date_end': date_end,
                'sortby': sortby,
                'search_in': search_in,
                'search': search,
            },
        )

        orders = SaleOrder.search(domain, order=sort_order, limit=self._items_per_page, offset=pager_values['offset'])

        values.update({
            'date': date_begin,
            'quotations': quotation_page and orders.sudo() or request.env['sale.order'],
            'orders': not quotation_page and orders.sudo() or request.env['sale.order'],

            'page_name': 'quote' if quotation_page else 'order',
            'pager': pager_values,
            'default_url': url,
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
            'search_in': search_in,
            'search': search,
            'searchbar_inputs': self._get_searchbar_inputs(),
        })

        return values



