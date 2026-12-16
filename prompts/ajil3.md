# Ажил 3 — self-healing ба семантик локатор

- AI: Copilot AI assistant (модель: интерфэйст ил харагдахгүй)
- Огноо: 2026-12-16
- Prompt:

> Доорх `demo-v2.html` DOM-д байсан `#loginBtn` локатор v1-ээс v2 руу шилжихэд эвдэрсэн. Энэ DOM-д таарах орлох локатор санал болгож, сонголтын үндэслэл болон итгэлцлийн түвшинг тайлбарла. Мөн Playwright-ийн семантик `getByRole('button', { name: 'Нэвтрэх' })` локаторын тогтвортой байдлыг харьцуул.

## Оролтын DOM

```html
<form class="auth-form">
  <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
  <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
  <button class="btn btn-primary" type="submit">Нэвтрэх</button>
</form>
```

## AI-ийн санал, гол хэсэг

> `page.locator('button[type="submit"]')`-ийг ашиглаж болно. Энэ DOM-д нэвтрэх формын submit товч ганц тул локатор таарах магадлал өндөр (итгэлцэл: дунд-өндөр, зөвхөн одоогийн DOM хүрээнд). ID-г найдахгүй бөгөөд товчны CSS ангиллын нэр солигдсон ч ажиллана. Харин submit товч нэмэгдэх, эсвэл товчны төрөл өөрчлөгдөхөд эвдэрч болно. `getByRole('button', { name: 'Нэвтрэх' })` нь хэрэглэгчид харагдах нэр/role-д тулгуурладаг тул CSS эсвэл HTML бүтцийн жижиг өөрчлөлтөд илүү тогтвортой.

`tests_pw/login.spec.ts` дахь self-healing тест дээрх AI-ийн санал болгосон CSS локаторыг, семантик тестэд `getByRole`-ийг тус тус ашиглана.

