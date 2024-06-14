document.addEventListener('DOMContentLoaded', () => {
    (document.querySelectorAll('.notification .delete') || []).forEach(($delete) => {
      const $notification = $delete.parentNode;
      const $section = $notification.parentNode
  
      $delete.addEventListener('click', () => {
        $notification.parentNode.removeChild($notification);
        $section.parentNode.removeChild($section);
      });
    });
  });

  
$(document).ready(function() {

    $(".navbar-burger").click(function() {
        $(".navbar-burger").toggleClass("is-active");
        $(".navbar-menu").toggleClass("is-active");
  
    });
  });
  
  $(document).ready(function() {
    $(".navbar-dropdown").click(function() {
        $(".navbar-dropdown").toggleClass("is-active");
    });
  });