(function ($) {
    'use strict';

    $(document).ready(function () {

        // Hide all submenus initially
        $('.nk-menu-sub').hide();

        // Auto-open submenu if parent is active (only if it has active submenu items)
        $('.nk-menu-item.has-sub.active').each(function () {
            let hasActiveChild = $(this).find('.nk-menu-sub .nk-menu-item.active').length > 0;
            if (hasActiveChild) {
                $(this).addClass('menu-open');
                $(this).children('.nk-menu-sub').show();
            }
        });

        // Toggle submenu on click - proper toggle behavior
        $('.nk-menu-toggle').on('click', function (e) {
            e.preventDefault();

            let parent = $(this).closest('.nk-menu-item.has-sub');
            let submenu = parent.children('.nk-menu-sub');
            let isCurrentlyOpen = parent.hasClass('menu-open');

            // Close other open submenus (accordion style)
            $('.nk-menu-item.has-sub').not(parent)
                .removeClass('menu-open')
                .children('.nk-menu-sub')
                .slideUp(150);

            // Toggle current submenu - true toggle behavior
            if (isCurrentlyOpen) {
                // Currently open, so close it
                parent.removeClass('menu-open');
                submenu.stop(true, true).slideUp(150);
            } else {
                // Currently closed, so open it
                parent.addClass('menu-open');
                submenu.stop(true, true).slideDown(150);
            }
        });

    });

})(jQuery);
