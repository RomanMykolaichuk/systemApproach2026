// ==========================================
// 1. ПІДКЛЮЧЕННЯ ЕЛЕМЕНТІВ HTML
// ==========================================

const form = document.getElementById("optimizationForm");
const canvas = document.getElementById("optimizationChart");
const ctx = canvas.getContext("2d");

function getValue(id) {
  return Number(document.getElementById(id).value);
}

function setText(id, text) {
  document.getElementById(id).textContent = text;
}

function format(value) {
  return value.toLocaleString("uk-UA", {
    maximumFractionDigits: 2,
  });
}

// ==========================================
// 2. ОТРИМАННЯ ВИХІДНИХ ДАНИХ
// ==========================================

function getParameters() {
  return {
    T: getValue("totalTime"),
    B: getValue("budget"),

    a: getValue("theoryEfficiency"),
    b: getValue("experimentEfficiency"),

    c1: getValue("theoryCost"),
    c2: getValue("experimentCost"),

    xmin: getValue("minTheory"),
    ymin: getValue("minExperiment"),
  };
}

// ==========================================
// 3. ВІДОБРАЖЕННЯ МАТЕМАТИЧНОЇ МОДЕЛІ
// ==========================================

function updateModel(p) {
  setText("objectiveFunction", `F = ${p.a}x + ${p.b}y → max`);

  setText("timeConstraint", `x + y ≤ ${p.T}`);

  setText("budgetConstraint", `${p.c1}x + ${p.c2}y ≤ ${p.B}`);

  setText("theoryConstraint", `x ≥ ${p.xmin}`);

  setText("experimentConstraint", `y ≥ ${p.ymin}`);
}

// ==========================================
// 4. ПОШУК ТОЧКИ ПЕРЕТИНУ ДВОХ ПРЯМИХ
// ==========================================

// Кожна пряма має вигляд:
// ax + by = c

function intersection(l1, l2) {
  const d = l1.a * l2.b - l2.a * l1.b;

  // Паралельні або тотожні прямі
  if (d === 0) {
    return null;
  }

  const x = (l1.c * l2.b - l2.c * l1.b) / d;

  const y = (l1.a * l2.c - l2.a * l1.c) / d;

  if (!Number.isFinite(x) || !Number.isFinite(y)) {
    return null;
  }

  return { x, y };
}

// ==========================================
// 5. ПЕРЕВІРКА ОБМЕЖЕНЬ
// ==========================================

function isFeasible(point, p) {
  const { x, y } = point;

  // Допуск для похибок чисел з плаваючою комою
  const eps = 0.00000001;

  return (
    x >= p.xmin - eps &&
    y >= p.ymin - eps &&
    x + y <= p.T + eps &&
    p.c1 * x + p.c2 * y <= p.B + eps
  );
}

// ==========================================
// 6. РОЗВ'ЯЗАННЯ ЗАДАЧІ ОПТИМІЗАЦІЇ
// ==========================================

function solveOptimization(p) {
  // Граничні прямі області розв'язків

  const lines = [
    { a: 1, b: 1, c: p.T },
    { a: p.c1, b: p.c2, c: p.B },
    { a: 1, b: 0, c: p.xmin },
    { a: 0, b: 1, c: p.ymin },
  ];

  const vertices = [];

  // Перебираємо всі пари прямих

  for (let i = 0; i < lines.length; i++) {
    for (let j = i + 1; j < lines.length; j++) {
      const point = intersection(lines[i], lines[j]);

      if (point && isFeasible(point, p)) {
        const exists = vertices.some(
          (v) =>
            Math.abs(v.x - point.x) < 0.00000001 &&
            Math.abs(v.y - point.y) < 0.00000001,
        );

        if (!exists) {
          vertices.push(point);
        }
      }
    }
  }

  // Якщо допустимих розв'язків немає

  if (vertices.length === 0) {
    return {
      vertices: [],
      best: null,
    };
  }

  // Пошук максимального значення цільової функції

  let best = null;

  for (const point of vertices) {
    const F = p.a * point.x + p.b * point.y;

    if (best === null || F > best.F) {
      best = {
        x: point.x,
        y: point.y,
        F: F,
      };
    }
  }

  return {
    vertices: vertices,
    best: best,
  };
}

// ==========================================
// 7. ПОБУДОВА ГРАФІКА
// ==========================================

function drawChart(p, result) {
  const W = canvas.width;
  const H = canvas.height;

  const left = 65;
  const right = 25;
  const top = 45;
  const bottom = 55;

  const plotWidth = W - left - right;
  const plotHeight = H - top - bottom;

  const limit = Math.max(p.T, p.xmin, p.ymin, 1) * 1.15;

  // Перетворення математичних координат
  // у координати екрана

  function X(x) {
    return left + (x / limit) * plotWidth;
  }

  function Y(y) {
    return H - bottom - (y / limit) * plotHeight;
  }

  function drawLine(x1, y1, x2, y2, color, width = 1) {
    ctx.beginPath();
    ctx.strokeStyle = color;
    ctx.lineWidth = width;

    ctx.moveTo(X(x1), Y(y1));
    ctx.lineTo(X(x2), Y(y2));

    ctx.stroke();
  }

  // Очищення графіка

  ctx.clearRect(0, 0, W, H);

  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, W, H);

  // Координатна сітка

  ctx.font = "11px Arial";

  for (let i = 0; i <= 5; i++) {
    const value = (limit * i) / 5;

    drawLine(value, 0, value, limit, "#e2e8f0");
    drawLine(0, value, limit, value, "#e2e8f0");

    ctx.fillStyle = "#64748b";

    ctx.textAlign = "center";
    ctx.fillText(format(value), X(value), Y(0) + 20);

    ctx.textAlign = "right";
    ctx.fillText(format(value), X(0) - 10, Y(value) + 4);
  }

  // Обмежуємо малювання межами графіка

  ctx.save();
  ctx.beginPath();
  ctx.rect(left, top, plotWidth, plotHeight);
  ctx.clip();

  // Область допустимих розв'язків

  if (result.vertices.length > 0) {
    const points = [...result.vertices];

    const centerX = points.reduce((sum, v) => sum + v.x, 0) / points.length;

    const centerY = points.reduce((sum, v) => sum + v.y, 0) / points.length;

    // Сортування вершин навколо центра

    points.sort((v1, v2) => {
      const angle1 = Math.atan2(v1.y - centerY, v1.x - centerX);

      const angle2 = Math.atan2(v2.y - centerY, v2.x - centerX);

      return angle1 - angle2;
    });

    ctx.beginPath();

    ctx.moveTo(X(points[0].x), Y(points[0].y));

    for (const point of points.slice(1)) {
      ctx.lineTo(X(point.x), Y(point.y));
    }

    ctx.closePath();

    ctx.fillStyle = "rgba(5, 150, 105, 0.20)";
    ctx.fill();

    ctx.strokeStyle = "#059669";
    ctx.lineWidth = 2;
    ctx.stroke();
  }

  // Обмеження часу: x + y = T

  drawLine(0, p.T, p.T, 0, "#2563eb", 2.5);

  // Обмеження бюджету: c1*x + c2*y = B

  if (p.c2 > 0 && p.c2 >= p.c1) {
    drawLine(0, p.B / p.c2, limit, (p.B - p.c1 * limit) / p.c2, "#dc2626", 2.5);
  } else if (p.c1 > 0) {
    drawLine(p.B / p.c1, 0, (p.B - p.c2 * limit) / p.c1, limit, "#dc2626", 2.5);
  }

  // Мінімальна тривалість робіт

  ctx.setLineDash([6, 5]);

  drawLine(p.xmin, 0, p.xmin, limit, "#9333ea", 2);

  drawLine(0, p.ymin, limit, p.ymin, "#ea580c", 2);

  ctx.setLineDash([]);

  ctx.restore();

  // Координатні осі

  drawLine(0, 0, limit, 0, "#142c43", 2);
  drawLine(0, 0, 0, limit, "#142c43", 2);

  // Вершини допустимої області

  for (const point of result.vertices) {
    ctx.beginPath();

    ctx.arc(X(point.x), Y(point.y), 4, 0, Math.PI * 2);

    ctx.fillStyle = "#142c43";
    ctx.fill();
  }

  // Оптимальна точка

  if (result.best) {
    const { x, y } = result.best;

    ctx.beginPath();

    ctx.arc(X(x), Y(y), 7, 0, Math.PI * 2);

    ctx.fillStyle = "#059669";
    ctx.fill();

    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.font = "bold 12px Arial";
    ctx.fillStyle = "#047857";
    ctx.textAlign = "center";

    const labelX = Math.max(85, Math.min(W - 85, X(x)));

    ctx.fillText(`Оптимум (${format(x)}; ${format(y)})`, labelX, Y(y) - 13);
  }

  // Підписи координатних осей

  ctx.fillStyle = "#142c43";
  ctx.font = "12px Arial";
  ctx.textAlign = "center";

  ctx.fillText("Теоретична робота, год", W / 2, H - 8);

  ctx.save();

  ctx.translate(14, H / 2);
  ctx.rotate(-Math.PI / 2);

  ctx.fillText("Експериментальна робота, год", 0, 0);

  ctx.restore();

  // Умовні позначення

  ctx.font = "bold 11px Arial";
  ctx.textAlign = "left";

  ctx.fillStyle = "#2563eb";
  ctx.fillText("● Час", 65, 15);

  ctx.fillStyle = "#dc2626";
  ctx.fillText("● Бюджет", 135, 15);

  ctx.fillStyle = "#9333ea";
  ctx.fillText("● Мін. теорія", 225, 15);

  ctx.fillStyle = "#ea580c";
  ctx.fillText("● Мін. експеримент", 340, 15);

  ctx.fillStyle = "#059669";
  ctx.fillText("● Допустима область", 65, 32);
}

// ==========================================
// 8. ВІДОБРАЖЕННЯ РЕЗУЛЬТАТІВ
// ==========================================

function showResults(p, result) {
  if (!result.best) {
    setText("optimalTheory", "—");
    setText("optimalExperiment", "—");
    setText("maxEfficiency", "—");
    setText("usedBudget", "—");
    setText("usedTime", "—");

    setText(
      "conclusion",
      "Допустимих розв'язків не існує. " +
        "Збільшіть доступні ресурси або зменшіть " +
        "мінімальну тривалість робіт.",
    );

    return;
  }

  const { x, y, F } = result.best;

  const usedTime = x + y;
  const usedBudget = p.c1 * x + p.c2 * y;

  const remainingTime = Math.max(0, p.T - usedTime);
  const remainingBudget = Math.max(0, p.B - usedBudget);

  setText("optimalTheory", format(x));
  setText("optimalExperiment", format(y));
  setText("maxEfficiency", format(F));
  setText("usedBudget", format(usedBudget));
  setText("usedTime", format(usedTime));

  let conclusion =
    `За заданих обмежень один з оптимальних планів ` +
    `передбачає ${format(x)} годин теоретичної ` +
    `та ${format(y)} годин експериментальної роботи. ` +
    `Максимальна умовна результативність становить ` +
    `${format(F)} балів. ` +
    `Буде використано ${format(usedTime)} годин ` +
    `та ${format(usedBudget)} грн. ` +
    `Залишок часу: ${format(remainingTime)} год. ` +
    `Залишок бюджету: ${format(remainingBudget)} грн.`;

  setText("conclusion", conclusion);
}

// ==========================================
// 9. ГОЛОВНА ФУНКЦІЯ ПРОГРАМИ
// ==========================================

function calculate() {
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const parameters = getParameters();

  updateModel(parameters);

  const result = solveOptimization(parameters);

  drawChart(parameters, result);

  showResults(parameters, result);
}

// ==========================================
// 10. ОБРОБКА ДІЙ КОРИСТУВАЧА
// ==========================================

form.addEventListener("submit", function (event) {
  event.preventDefault();

  calculate();
});

// Відновлення початкових параметрів

form.addEventListener("reset", function () {
  setTimeout(calculate, 0);
});

// Перший розрахунок під час відкриття сайту

calculate();
