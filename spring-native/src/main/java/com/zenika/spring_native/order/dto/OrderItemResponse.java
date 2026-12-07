package com.zenika.spring_native.order.dto;

import java.math.BigDecimal;
import java.util.UUID;

public record OrderItemResponse(UUID id, String sku, int quantity, BigDecimal unitPrice) {
}
