function themMon(banId, monAnId) {
    if (!banId) {
        alert("Vui lòng chọn bàn ở tab Phòng bàn trước khi gọi món!");
        return;
    }

    let slInput = document.getElementById(`sl-${monAnId}`);
    let gcInput = document.getElementById(`gc-${monAnId}`);
    let soLuong = slInput ? parseInt(slInput.value) : 1;
    let ghiChu = gcInput ? gcInput.value : '';

    if (isNaN(soLuong) || soLuong <= 0) {
        alert("Dữ liệu không hợp lệ! Vui lòng nhập số lượng lớn hơn 0.");
        return;
    }

    fetch('/api/goi-mon', {
        method: 'post',
        body: JSON.stringify({
            'ban_id': banId,
            'mon_an_id': monAnId,
            'so_luong': soLuong,
            'ghi_chu': ghiChu
        }),
        headers: { 'Content-Type': 'application/json' }
    }).then(res => res.json()).then(data => {
        if (data.status === 200)
            location.reload();
        else
            alert(data.err_msg);
    });
}

function guiBep(banId) {
    if (!banId) {
        alert("Chưa chọn bàn!");
        return;
    }
    if (confirm("Xác nhận gửi phiếu gọi món xuống bếp?") === true) {
        fetch('/api/gui-bep', {
            method: 'post',
            body: JSON.stringify({ 'ban_id': banId }),
            headers: { 'Content-Type': 'application/json' }
        }).then(res => res.json()).then(data => {
            if (data.status === 200) {
                alert("Gửi bếp thành công!");
                location.reload();
            } else {
                alert(data.err_msg);
            }
        });
    }
}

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

function drawChart(data, labels, title, type='pie', canvasId='myChart') {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    let colors = [];
    for (let i = 0; i < data.length; i++)
        colors.push(`rgb(${parseInt(Math.random()*255)}, ${parseInt(Math.random()*255)}, ${parseInt(Math.random()*255)})`);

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