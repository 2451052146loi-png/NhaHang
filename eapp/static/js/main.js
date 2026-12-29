function layKeyGioTam(banId) {
    return `gio_tam_${banId}`;
}

function layGioTam(banId) {
    if (!banId) return {};
    try {
        return JSON.parse(localStorage.getItem(layKeyGioTam(banId)) || '{}');
    } catch {
        return {};
    }
}

function luuGioTam(banId, cart) {
    localStorage.setItem(layKeyGioTam(banId), JSON.stringify(cart));
}

function hienThiGioTam(banId) {
    const tbody = document.getElementById('gio-tam-body');
    const tongEl = document.getElementById('gio-tam-tong');
    if (!tbody || !tongEl) return;

    const items = Object.values(layGioTam(banId));
    if (items.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted">Chưa có món nào trong phiếu</td></tr>';
        tongEl.textContent = '0 VNĐ';
        return;
    }

    let tong = 0;
    tbody.innerHTML = items.map(ct => {
        const thanhTien = ct.so_luong * ct.don_gia;
        tong += thanhTien;
        const ghiChuHtml = ct.ghi_chu ? `<br><small class="text-muted">(${ct.ghi_chu})</small>` : '';
        return `
            <tr>
                <td>${ct.ten_mon}${ghiChuHtml}</td>
                <td>${ct.so_luong}</td>
                <td>${Number(ct.don_gia).toLocaleString('vi-VN')}</td>
                <td>${Number(thanhTien).toLocaleString('vi-VN')}</td>
                <td><button class="btn btn-outline-danger btn-sm" onclick="xoaMon('${banId}', '${ct.mon_an_id}')">Xóa</button></td>
            </tr>
        `;
    }).join('');
    tongEl.textContent = `${Number(tong).toLocaleString('vi-VN')} VNĐ`;
}

function themMon(banId, monAnId, tenMon, donGia) {
    if (!banId) {
        alert("Vui lòng chọn bàn ở tab Phòng bàn trước khi gọi món!");
        return;
    }

    let slInput = document.getElementById(`sl-${monAnId}`);
    let gcInput = document.getElementById(`gc-${monAnId}`);
    let soLuong = slInput ? parseInt(slInput.value) : 1;
    let ghiChu = gcInput ? gcInput.value.trim() : '';

    if (isNaN(soLuong) || soLuong <= 0) {
        alert("Dữ liệu không hợp lệ! Vui lòng nhập số lượng lớn hơn 0.");
        return;
    }

    const cart = layGioTam(banId);
    const key = String(monAnId);
    if (cart[key]) {
        cart[key].so_luong += soLuong;
        if (ghiChu) cart[key].ghi_chu = ghiChu;
    } else {
        cart[key] = {
            mon_an_id: monAnId,
            ten_mon: tenMon,
            don_gia: Number(donGia),
            so_luong: soLuong,
            ghi_chu: ghiChu
        };
    }
    luuGioTam(banId, cart);
    hienThiGioTam(banId);
    if (slInput) slInput.value = 1;
    if (gcInput) gcInput.value = '';
}

function xoaMon(banId, monAnId) {
    const cart = layGioTam(banId);
    delete cart[String(monAnId)];
    luuGioTam(banId, cart);
    hienThiGioTam(banId);
}

function guiBep(banId) {
    if (!banId) {
        alert("Chưa chọn bàn!");
        return;
    }
    const items = Object.values(layGioTam(banId));
    if (items.length === 0) {
        alert("Chưa có món nào trong phiếu để gửi bếp!");
        return;
    }
    if (confirm("Xác nhận gửi phiếu gọi món xuống bếp?") === true) {
        fetch('/api/gui-bep', {
            method: 'post',
            body: JSON.stringify({ 'ban_id': banId, 'items': items }),
            headers: { 'Content-Type': 'application/json' }
        }).then(res => res.json()).then(data => {
            if (data.status === 200) {
                localStorage.removeItem(layKeyGioTam(banId));
                alert("Gửi bếp thành công!");
                location.reload();
            } else {
                alert(data.err_msg);
            }
        });
    }
}

document.addEventListener('DOMContentLoaded', () => {
    const table = document.getElementById('gio-tam-table');
    if (table) {
        hienThiGioTam(table.dataset.banId);
    }
});

function daDocThongBao(tbId) {
    fetch(`/api/thong-bao/${tbId}/da-doc`, {
        method: 'put'
    }).then(res => res.json()).then(data => {
        if (data.status === 200)
            location.reload();
    });
}

function capNhatBep(chiTietId, trangThai) {
    fetch(`/api/bep/${chiTietId}`, {
        method: 'put',
        body: JSON.stringify({ 'trang_thai': trangThai }),
        headers: { 'Content-Type': 'application/json' }
    }).then(res => res.json()).then(data => {
        if (data.status === 200)
            location.reload();
        else
            alert(data.err_msg);
    });
}

function xacNhanThanhToan(phieuId) {
    if (confirm("Xác nhận thanh toán hóa đơn này?") === true) {
        fetch(`/api/thanh-toan/${phieuId}`, {
            method: 'post'
        }).then(res => res.json()).then(data => {
            if (data.status === 200) {
                alert("Thanh toán thành công!");
                window.location.href = `/thanh-toan?hoa_don_id=${data.hoa_don_id}`;
            } else {
                alert(data.err_msg);
            }
        });
    }
}

function drawChart(data, labels, title, type = 'pie', canvasId = 'myChart') {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    let colors = [];
    for (let i = 0; i < data.length; i++)
        colors.push(`rgb(${parseInt(Math.random() * 255)}, ${parseInt(Math.random() * 255)}, ${parseInt(Math.random() * 255)})`);

    let config = {
        type: type,
        data: {
            labels: labels,
            datasets: [{
                label: title,
                data: data,
                borderWidth: 1,
                backgroundColor: colors
            }]
        }
    };

    if (type === 'bar') {
        config.options = { scales: { y: { beginAtZero: true } } };
    }

    new Chart(ctx, config);
}