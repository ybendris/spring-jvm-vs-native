package com.zenika.spring_native.order.dto;

import java.math.BigDecimal;

public record OrderItemRequest(String sku, int quantity, BigDecimal unitPrice) {
}
