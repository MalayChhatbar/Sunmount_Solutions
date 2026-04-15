function optionListHtml() {
  const codes = window.PRODUCT_CODES || [];
  return codes.map((code) => `<option value="${code}">${code}</option>`).join("");
}

function addOrderLine() {
  const target = document.getElementById("order-lines");
  if (!target) return;
  const row = document.createElement("div");
  row.className = "grid line-row";
  row.innerHTML = `
    <select class="line-product">${optionListHtml()}</select>
    <input class="line-qty" type="number" min="1" value="1" />
    <input class="line-price" type="number" step="0.01" placeholder="Unit price (optional)" />
    <button type="button" onclick="this.parentElement.remove()">Remove</button>
  `;
  target.appendChild(row);
}

function addRawLine() {
  const target = document.getElementById("raw-lines");
  if (!target) return;
  const row = document.createElement("div");
  row.className = "grid line-row";
  row.innerHTML = `
    <select class="raw-product">${optionListHtml()}</select>
    <input class="raw-qty" type="number" min="1" value="1" />
    <button type="button" onclick="this.parentElement.remove()">Remove</button>
  `;
  target.appendChild(row);
}

document.addEventListener("DOMContentLoaded", () => {
  addOrderLine();
  addRawLine();

  const orderForm = document.getElementById("order-form");
  if (orderForm) {
    orderForm.addEventListener("submit", (event) => {
      const rows = [...document.querySelectorAll("#order-lines .line-row")];
      const items = rows
        .map((row) => {
          const product_code = row.querySelector(".line-product")?.value;
          const quantity = parseInt(row.querySelector(".line-qty")?.value || "0", 10);
          const unitPriceRaw = row.querySelector(".line-price")?.value || "";
          const parsed = { product_code, quantity };
          if (unitPriceRaw !== "") parsed.unit_price = Number(unitPriceRaw);
          return parsed;
        })
        .filter((item) => item.product_code && item.quantity > 0);
      if (!items.length) {
        event.preventDefault();
        alert("Add at least one product.");
        return;
      }
      document.getElementById("items_json").value = JSON.stringify(items);
    });
  }

  const wipStartForm = document.getElementById("wip-start-form");
  if (wipStartForm) {
    wipStartForm.addEventListener("submit", (event) => {
      const rows = [...document.querySelectorAll("#raw-lines .line-row")];
      const raw = rows
        .map((row) => ({
          product_code: row.querySelector(".raw-product")?.value,
          quantity: parseInt(row.querySelector(".raw-qty")?.value || "0", 10),
        }))
        .filter((item) => item.product_code && item.quantity > 0);
      if (!raw.length) {
        event.preventDefault();
        alert("Add at least one raw material.");
        return;
      }
      document.getElementById("raw_materials_json").value = JSON.stringify(raw);
    });
  }

  const orderSearch = document.getElementById("order-search");
  if (orderSearch) {
    orderSearch.addEventListener("input", () => {
      const q = orderSearch.value.toLowerCase().trim();
      document.querySelectorAll("#order-list .list-item").forEach((el) => {
        const text = (el.textContent || "").toLowerCase();
        el.style.display = text.includes(q) ? "" : "none";
      });
    });
  }
});

