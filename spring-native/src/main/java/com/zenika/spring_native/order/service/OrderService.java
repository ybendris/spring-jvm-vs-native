package com.zenika.spring_native.order.service;

import com.zenika.spring_native.order.dto.CreateOrderRequest;
import com.zenika.spring_native.order.dto.OrderItemRequest;
import com.zenika.spring_native.order.dto.OrderItemResponse;
import com.zenika.spring_native.order.dto.OrderResponse;
import com.zenika.spring_native.order.entity.OrderEntity;
import com.zenika.spring_native.order.entity.OrderItemEntity;
import com.zenika.spring_native.order.entity.OrderStatus;
import com.zenika.spring_native.order.repository.OrderRepository;
import java.math.BigDecimal;
import java.time.Instant;
import java.util.List;
import java.util.UUID;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class OrderService {

    private final OrderRepository orderRepository;

    public OrderService(OrderRepository orderRepository) {
        this.orderRepository = orderRepository;
    }

    @Transactional
    public OrderResponse createOrder(CreateOrderRequest request) {
        List<OrderItemRequest> requestedItems = request.items() == null ? List.of() : request.items();

        BigDecimal totalAmount = requestedItems.stream()
                .map(item -> item.unitPrice().multiply(BigDecimal.valueOf(item.quantity())))
                .reduce(BigDecimal.ZERO, BigDecimal::add);

        OrderEntity order = new OrderEntity(
                request.customerEmail(),
                totalAmount,
                OrderStatus.CREATED,
                Instant.now()
        );

        for (OrderItemRequest item : requestedItems) {
            order.addItem(new OrderItemEntity(item.sku(), item.quantity(), item.unitPrice()));
        }

        OrderEntity saved = orderRepository.save(order);
        return toResponse(saved);
    }

    @Transactional(readOnly = true)
    public List<OrderResponse> listRecentOrders() {
        return orderRepository.findTop50ByOrderByCreatedAtDesc().stream()
                .map(this::toResponse)
                .toList();
    }

    @Transactional(readOnly = true)
    public OrderResponse getOrder(UUID id) {
        return orderRepository.findWithItemsById(id)
                .map(this::toResponse)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Order not found: " + id));
    }

    private OrderResponse toResponse(OrderEntity order) {
        List<OrderItemResponse> itemResponses = order.getItems().stream()
                .map(item -> new OrderItemResponse(
                        item.getId(),
                        item.getSku(),
                        item.getQuantity(),
                        item.getUnitPrice()
                ))
                .toList();

        return new OrderResponse(
                order.getId(),
                order.getCustomerEmail(),
                itemResponses,
                order.getTotalAmount(),
                order.getStatus(),
                order.getCreatedAt()
        );
    }
}
