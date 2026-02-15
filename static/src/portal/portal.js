/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.OrderForm = publicWidget.Widget.extend({
    selector: 'form[action="/my/sale_order/submit"]',   // <-- match your XML form action
    events: {
        'click #add-line-btn': '_onAddLine',
        'click .remove-line': '_onRemoveLine',
        'input .qty-input': '_onLineChange',
        'input .price-input': '_onLineChange',
    },

    start: function () {
        this._super(...arguments);

        // Cache the clean product options from the very first select
        this.productOptionsHtml = this.$('.order-line:first select.o_select2').html();

        // Init Select2 on page load
        this._initSelect2();
        this._recalculateTotals();
    },

    /**
     * Initialize Select2 on product selects
     */
    _initSelect2: function () {
        if ($.fn.select2) {
            this.$('select.o_select2').select2({
                width: '100%',
                placeholder: 'Search...',
                allowClear: true
            });
        }
    },

    /**
     * Add a new order line as <tr>
     */
    _onAddLine: function (ev) {
        ev.preventDefault();

        // Build fresh row
        var $newLine = $(`
            <tr class="order-line">
                <td>
                    <select name="product_id[]" class="form-control o_select2" required="1">
                        <option value="" selected="selected"></option>
                        ${this.productOptionsHtml}
                    </select>
                </td>
                <td>
                    <input type="number" name="qty[]" class="form-control qty-input" required="1" min="1"/>
                </td>
                <td>
                    <input type="number" name="price_unit[]" class="form-control price-input" required="1" min="0.01" step="0.01"/>
                </td>
                <td class="line-total text-end">0.00</td>
                <td class="text-center">
                    <button type="button" class="btn btn-danger btn-sm remove-line">X</button>
                </td>
            </tr>
        `);

        // Append to tbody
        $('#order-lines-container').append($newLine);

        // Init Select2 only on the new row
        $newLine.find('select.o_select2').select2({
            width: '100%',
            placeholder: 'Search...',
            allowClear: true
        });
        this._recalculateTotals();
    },

    /**
     * Remove an order line
     */
    _onRemoveLine: function (ev) {
        ev.preventDefault();
        var $line = $(ev.currentTarget).closest('tr.order-line');
        if ($('.order-line').length > 1) {
            $line.remove();
            this._recalculateTotals();
        }
    },

    _onLineChange: function () {
        this._recalculateTotals();
    },

    _recalculateTotals: function () {
        var grandTotal = 0;
        this.$('.order-line').each(function () {
            var qty = parseFloat($(this).find('.qty-input').val()) || 0;
            var price = parseFloat($(this).find('.price-input').val()) || 0;
            var lineTotal = qty * price;
            $(this).find('.line-total').text(lineTotal.toFixed(2));
            grandTotal += lineTotal;
        });
        $('#grand-total').text(grandTotal.toFixed(2));
    },
});

return publicWidget.registry.OrderForm;
