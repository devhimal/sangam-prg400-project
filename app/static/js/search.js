$(document).ready(function() {
    $('#search').on('keyup', function() {
        let query = $(this).val();
        if (query.length > 2) {
            $.ajax({
                url: '/search',
                data: { q: query },
                success: function(data) {
                    let results = $('#search-results');
                    results.empty();
                    data.forEach(function(product) {
                        results.append(`<a href="/products/${product.id}" class="list-group-item list-group-item-action">${product.name}</a>`);
                    });
                }
            });
        }
    });
});
