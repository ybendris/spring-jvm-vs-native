package com.zenika.spring_jvm.order.dto;

import java.math.BigDecimal;
import java.util.UUID;

public record OrderItemResponse(UUID id, String sku, int quantity, BigDecimal unitPrice) {
}
