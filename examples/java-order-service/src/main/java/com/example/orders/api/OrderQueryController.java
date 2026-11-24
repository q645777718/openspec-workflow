package com.example.orders.api;

import com.example.orders.domain.OrderRecord;
import com.example.orders.repo.OrderRepository;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/orders")
public class OrderQueryController {

    private final OrderRepository orders;

    public OrderQueryController(OrderRepository orders) {
        this.orders = orders;
    }

    @GetMapping("/{orderId}")
    public ResponseEntity<OrderRecord> get(@PathVariable String orderId) {
        OrderRecord row = orders.find(orderId);
        return row == null ? ResponseEntity.notFound().build() : ResponseEntity.ok(row);
    }
}
