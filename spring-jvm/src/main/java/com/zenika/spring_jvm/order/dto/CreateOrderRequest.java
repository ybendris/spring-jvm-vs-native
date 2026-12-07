package com.zenika.spring_jvm.order.dto;

import java.util.List;

public record CreateOrderRequest(String customerEmail, List<OrderItemRequest> items) {
}
