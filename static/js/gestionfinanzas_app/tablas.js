$(document).ready(function () {
    $('table.datatable-finanzas').each(function () {
        const $table = $(this);
        if ($.fn.DataTable.isDataTable($table)) {
            return;
        }
        const totalCols = $table.find('thead th').length;
        $table.DataTable({
            responsive: true,
            pageLength: 10,
            lengthMenu: [5, 10, 25, 50],
            order: [[0, 'desc']],
            columnDefs: [
                { orderable: false, searchable: false, targets: totalCols - 1 }
            ]
        });
    });
});
