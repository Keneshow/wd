(function($) {
  "use strict";

  // --- Общие UI инициализации ---
  $(document).on('click', '.menu-toggle > a', function (e) {
    e.preventDefault();
    $('#responsive-nav').toggleClass('active');
  });

  $(document).on('click', '.cart-dropdown', function (e) {
    e.stopPropagation();
  });

  // Управление количеством товара
  $('.input-number').each(function() {
    let $input = $(this).find('input[type="number"]');
    $(this).find('.qty-up').on('click', () => {
      $input.val(parseInt($input.val()) + 1).change();
      updatePriceSliderFromInput();
    });
    $(this).find('.qty-down').on('click', () => {
      let val = parseInt($input.val()) - 1;
      $input.val(val < 1 ? 1 : val).change();
      updatePriceSliderFromInput();
    });
  });

  // Слайдер цен
  const priceInputMin = document.getElementById('price-min');
  const priceInputMax = document.getElementById('price-max');
  const priceSlider = document.getElementById('price-slider');

  if (priceSlider) {
    noUiSlider.create(priceSlider, {
      start: [1000, 999999],
      connect: true,
      step: 1,
      range: {
        'min': 1,
        'max': 999999
      }
    });

    priceSlider.noUiSlider.on('update', function(values, handle) {
      const value = Math.round(values[handle]);
      if (handle === 0) priceInputMin.value = value;
      else priceInputMax.value = value;
    });
  }

  function updatePriceSliderFromInput() {
    let min = parseInt(priceInputMin?.value) || 1;
    let max = parseInt(priceInputMax?.value) || 999999;
    if (min > max) min = max;
    priceSlider?.noUiSlider?.set([min, max]);
  }

  priceInputMin?.addEventListener('change', updatePriceSliderFromInput);
  priceInputMax?.addEventListener('change', updatePriceSliderFromInput);

  // --- Логика корзины ---

  // Получение CSRF токена из cookie
  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === (name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }
  const csrftoken = getCookie('csrftoken');

  // Функция отправки POST запроса с csrf и urlencoded данными
  function postData(url = '', data = {}) {
    return fetch(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
        'X-CSRFToken': csrftoken,
        'X-Requested-With': 'XMLHttpRequest',
      },
      body: new URLSearchParams(data)
    }).then(response => {
      if (!response.ok) throw new Error('Network error');
      return response.json(); // Ждем JSON с { html: '...' }
    });
  }

  // Обновление UI корзины HTML
  function updateCart(html) {
    const cartList = document.getElementById('cart-list');
    if (cartList) {
      cartList.innerHTML = html;
      attachCartHandlers(); // Навесить обработчики заново
    }
  }

  // Добавить товар в корзину (глобально)
  window.addToCart = function(productId, quantity = 1) {
    return postData('/orders/add-to-cart/', {
      product_id: productId,
      quantity: quantity
    })
    .then(data => {
      if (data.html) {
        updateCart(data.html);
      } else {
        alert('Ошибка при обновлении корзины');
      }
    })
    .catch(() => alert('Ошибка при добавлении товара в корзину'));
  };

  // Удалить товар из корзины (глобально)
  window.removeFromCart = function(productId) {
    return postData('/orders/remove-from-cart/', { product_id: productId })
    .then(data => {
      if (data.html) {
        updateCart(data.html);
      } else {
        alert('Ошибка при обновлении корзины');
      }
    })
    .catch(() => alert('Ошибка при удалении товара из корзины'));
  };

  // Изменить количество (глобально)
  window.changeQty = function(productId, delta) {
    return postData('/orders/change-qty/', { product_id: productId, delta: delta })
    .then(data => {
      if (data.html) {
        updateCart(data.html);
      } else {
        alert('Ошибка при обновлении корзины');
      }
    })
    .catch(() => alert('Ошибка при изменении количества товара'));
  };

  // Навешиваем обработчики на кнопки внутри корзины
 function attachCartHandlers() {
  document.querySelectorAll('.qty-increase').forEach(button => {
    button.onclick = function () {
      const row = this.closest('.cart-card');
      const pid = row.getAttribute('data-product-id');

      // Проверяем, что product-id существует
      if (!pid || isNaN(pid)) {
        console.error('Invalid product ID:', pid);
        return;  // Прерываем выполнение функции, если id некорректное
      }

      window.changeQty(pid, 1);
    };
  });

  document.querySelectorAll('.qty-decrease').forEach(button => {
    button.onclick = function () {
      const row = this.closest('.cart-card');
      const pid = row.getAttribute('data-product-id');

      // Проверяем, что product-id существует
      if (!pid || isNaN(pid)) {
        console.error('Invalid product ID:', pid);
        return;
      }

      window.changeQty(pid, -1);
    };
  });

  document.querySelectorAll('.remove-item').forEach(button => {
    button.onclick = function () {
      const row = this.closest('.cart-card');
      const pid = row.getAttribute('data-product-id');

      // Проверяем, что product-id существует
      if (!pid || isNaN(pid)) {
        console.error('Invalid product ID:', pid);
        return;
      }

      window.removeFromCart(pid);
    };
  });
}

  // При загрузке документа навесим обработчики корзины и кнопок добавления в корзину
  document.addEventListener('DOMContentLoaded', function () {
    attachCartHandlers();

    // Кнопки "Добавить в корзину" в списках товаров
    document.querySelectorAll('.add-to-cart-btn').forEach(button => {
      button.addEventListener('click', () => {
        const productId = button.dataset.id;
        const qtyInput = document.getElementById(`quantity-${productId}`);
        const quantity = qtyInput ? parseInt(qtyInput.value) || 1 : 1;
        window.addToCart(productId, quantity);
      });
    });

    // Пример для избранного
    $(document).on('click', '.add-to-wishlist', function (e) {
      e.preventDefault();
      Swal.fire({
        icon: 'info',
        title: 'Добавлено!',
        text: 'Товар добавлен в избранное.',
        timer: 1500,
        showConfirmButton: false
      });
    });

    // Быстрый просмотр
    $(document).on('click', '.quick-view', function (e) {
      e.preventDefault();
      Swal.fire({
        icon: 'info',
        title: 'Быстрый просмотр',
        text: 'Открытие предпросмотра товара...',
        timer: 1200,
        showConfirmButton: false
      });
    });
  });

})(jQuery);
