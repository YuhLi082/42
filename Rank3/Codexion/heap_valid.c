/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   heap_valid.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 02:00:59 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 02:00:59 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

t_req	*heap_peek_valid(t_heap *heap, t_sim *sim)
{
	while (heap->size > 0
		&& (heap->items[1]->cancelled || heap->items[1]->granted))
		heap_pop_raw(heap, sim);
	if (heap->size == 0)
		return (NULL);
	return (heap->items[1]);
}

t_req	*heap_pop_valid(t_heap *heap, t_sim *sim)
{
	heap_peek_valid(heap, sim);
	return (heap_pop_raw(heap, sim));
}
