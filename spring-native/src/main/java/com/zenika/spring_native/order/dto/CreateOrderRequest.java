package com.zenika.spring_native.order.dto;

import java.util.List;

public record CreateOrderRequest(String customerEmail, List<OrderItemRequest> items) {
}
