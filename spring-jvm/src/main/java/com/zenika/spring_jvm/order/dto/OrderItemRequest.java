package com.zenika.spring_jvm.order.dto;

import java.math.BigDecimal;

public record OrderItemRequest(String sku, int quantity, BigDecimal unitPrice) {
}
